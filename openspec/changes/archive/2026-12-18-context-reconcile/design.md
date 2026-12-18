## Context

The context system replaces the question ledger. Changes 1 to 5 built it beside the old ledger: the core, the record command, the prints, the Inbox reader, the hooks, the proposer, the search and the outputs. Nothing calls them yet. This change is the reconcile pass of the stack, built only after the Ship change is released: it moves every skill from the old tool to the new commands, builds the converter and proves it on copies and in a live trial in a scratch repo (a run at work is converted later, when it resumes on the released plugin), ports the features that the Build, Verify and Ship changes added to the old tool in the meantime, removes the old tool, its tests and its specs, raises the config version for the capture key, and tries a whole run live.

The old ledger is `skills/ledger/ledger.py` with `questions.yaml`, `run.yaml` and the `decisions.md` that it prints. About 26 files outside the tests name it (the consumer matrix in the evidence). The design of the whole system is `docs/design/context-system.md`; this change is its change 6.

Other changes are in flight while this one is written, and they edit the same files: the workspace change (config version 4), the Build change (version 5, which edits `ledger.py` and the run folder), the Verify and Ship changes, the reporting run, and the change `runbook-road`, which adds a `finding` type and three step names to the old tool. This change is written against `main` as it stands now. The build rebases on the released Ship change first, and the tasks of section 8 name what to look for in each of them.

The build stopped at S4 on a design flaw, and this plan is its refine. The plan proved the skill text with tests that read the prose of the skills, and the suite holds no word test since the testing-optimization change (plugin-release, "The suite holds no word test"). The skill text is now proven by no test: its slices are text-only slices, verify's reader and the live trial of S11 check them, and one rule of the tree check fails any file of the kit that names the old tool or its files. The four commands that the PR rewrite added to the old tool (`name`, `thread`, `part` and `block`) move into the context commands, with the criterion of a project's test strategy that the Build change added to `critical add`.

## Goals / Non-goals

Goals:

- The converter turns an old ledger into a log, once, proven on copies and in a live trial in a scratch repo; no run at work is converted in this change, a run is converted later when it resumes on the released plugin; archived ledgers stay frozen.
- Every skill, hook and doc calls the new commands, and none calls `ledger.py`; a rule of the tree check keeps it so at every commit.
- The name check, the thread, the part and the box of a pull request, which the PR rewrite added to the old tool, run on the context commands.
- Verify keeps its finding records and the debt log, and writes a note in the run's log for each lead that gets a debt entry.
- No feature of a change released meanwhile is lost: each runs on the log.
- The old tool, its tests, its fixtures and its specs are gone.
- The config version holds the capture key, with a step, a guide section and a record.
- One live trial of a whole run on the new commands shows that agents follow the text.

Non-goals:

- No new record type or hook, and no command beyond what the old tool already did: changes 1 to 5 hold the rest. The two prints `context-print name` and `context-print block` take over `ledger.py name` and `ledger.py block`, and the thread and the part of a run are kinds of the `event` type. A feature of a released change that needs a type adds a type file, as the design allows.
- No conversion of archived ledgers, and none of the Inbox saves (`inbox/<thread>.json`), which no reader ever opened.
- No change of the rules of the context system: the types, the replay, the prints and the interface sheet are settled in the design. The exceptions are the lead, which the owner's decision under Decisions changes, and the commands of the old tool that the PR rewrite and the Build change added, which the owner's answer moves into the context commands.
- No test that reads the prose of a skill or a doc: the suite holds no word test.
- No merge or release: the six changes merge in order after the reconcile pass, which the release step decides.

## Risks

- The base moves. The Build, Verify, Ship, workspace and reporting changes land before this one is built. A task that names a feature to port is only as good as its search of the merged code, so section 8 lists what to look for and ends with a re-run of the spec sweep.
- Delta specs collide. The workspace change and `runbook-road` hold deltas on `run-folder`, `ledger-tool` and `question-ledger`. At the build, a MODIFIED requirement of this change must still find its name in `openspec/specs/`; the first task of section 9 checks that.
- Old runs hold forms the map does not cover. The converter refuses such a run and writes nothing, so a gap shows at the first conversion and not later.
- No test proves the skill text. A stale call of the old tool fails the tree check at every commit, but a rule written wrongly in new words passes it: verify's reader checks each scenario of a text-only slice, and the live trial of S11 shows whether agents follow the text.
- The build order differs from the slice numbers: S14 and S15 ran before S4, S18 and S17 run before S8, and S12 runs before S9. The line at the top of the section Slices gives the order.

## Decisions

The decisions of the six changes of the context system are in `openspec/changes/context-core/decisions.md`; the design is `docs/design/context-system.md`.

The owner decided on 2026-12-17 that the debt log is the one list of leads. `findings.py`, `findings.yaml` and the debt log stay as the Verify change built them. The run's log keeps a note of each lead, a `lead` record that names its debt entry and takes no status, so that a resumed session and a later Analyse-and-Learn skill see it. The lead list of change 5 goes in S7: the print `leads` with its cards and `docs/leads.md`, the states of a lead, the match of a lead card in the Inbox reader, and `context-output issue`. This replaces the answers on where a lead lives and on who commits the leads print in the decisions of `context-core`.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The converter | Its command line on copies of old ledgers, with made-up text, and in the live trial in a scratch repo; no run at work is converted | Each old entry form becoming records; the refusals with exit 1 and 2; the old files left as they were | Forms of ledgers that are not at work: the owner froze those | none |
| The skill text | Not proven by a test | None by a test: verify's reader checks each scenario against the text, the rule of the tree check on the old tool fails a stale name of the old tool or its files at every commit, and the live trial of S11 shows a whole run | The suite holds no word test (plugin-release, the owner's answer in the testing-optimization change), so no test reads the prose of a skill or a doc; a missing rule or a rule in wrong words is caught by review only | A session of Claude Code or agy, in the live trial only |
| The tree-check rule | The command line of the tree check, `maintainer/check_tree.py --tree`, on a scratch copy of the kit with one planted name | A name of the old tool or its files in a skill, a hook, a reference doc or `README.md`, with the file and the line; the converter and the migration files left out | A stale call written in other words, such as "the ledger tool", which verify's reader catches | none |
| The context commands | The command lines of `context-print`, `context-record` and the start script of the chief of staff, run on a scratch run folder in a scratch git repo | The kebab form and the limits of a run name, a taken name, the box of a pull request with its thread and its part, the `thread` and `part` events and their refusals, a criterion of the project's test strategy, a departure in the decisions print | Whether a session calls them where the text says, which the live trial shows | git, in the scratch repo |
| The lead note | The command lines of `context-record`, `context-print`, `context-inbox` and `context-output` on a scratch run folder, as the tests of change 5 run them | A lead with its debt id; a status on a lead refused; the `Leads:` lines of the resume print; the leads print and the issue text gone | Whether the Verify session writes a note for each debt entry, which the live trial shows | none |
| The compaction hook | The hook script run as a command, fed the hook JSON of the compaction hooks on standard input, over a scratch home with run folders that hold a log | The run found by its log, the text for the session after a compaction, the silence on every fault | A compaction that the harness starts by itself | The harness that calls the hook |
| The capture hooks | The command line of `skills/context/context-capture.py <event>`, fed the hook JSON of the fixtures of change 4 on standard input, over a scratch home, a scratch repo and a scratch Inbox, as the tests of change 4 run it | The budgets widened by `CONTEXT_BUDGET_FACTOR`; the real budgets with the variable unset or not a number; the timeouts of the hook config unchanged | Whether a busy machine keeps a hook under its real budget, which only the budget tests measure | none |
| The multi-choice card | The command lines of `context-record`, `context-print` and `context-inbox` on a scratch run folder, with a scratch copy of the Plannotator data fixture of change 2 for the reader | The card record and its refusals, the answer with its picks and its refusals, the `:::question-multi` block and the chat form, the match of a ticked card, an unclear card as a fault, the decisions print of a card, the second look on a card | Whether the Idea phase sends a card where `LEVELS.md` says, which the live trial shows; the real Plannotator, whose answer form of a card the evidence of #73 records | Plannotator's files, in the fixture only |
| The config key | The command line of the migration program on fixture `i2c.yaml` files, the command line of the check script, and the tree check of the version | The step that changes only the line of the version, the four places of the version in step, the record of the keys | What the key does at run time, which the tests of change 4 hold | none |

## Interface sheet

Settled at Program design.

### The converter

```text
context-convert --run <run folder> [--ledger <questions.yaml>] [--dry-run]
```

- Run as `python3 <plugin root>/skills/context/<command>.py`, like every command of the context system; `context-convert` is its short form.
- `--run`: the full path of the run folder, as the lines of `RUN.md` print it. The log is written there.
- `--ledger`: the old ledger; default `questions.yaml` in the run folder. A run whose write stage moved the ledger into its change folder names it here.
- `--dry-run`: print the count of records for each type that a conversion would write, and write nothing.
- Reads `questions.yaml` and `run.yaml`; writes `log.jsonl` through the core, so each record is checked against its type and each home path is written as `<home>/`. It passes the time of each old record as the `at` of `context_core.append`, the one caller of that option.
- It keeps every entry of an old ledger: it writes a record for each, or refuses the run and writes nothing. An event of the old steps `explore` and `propose` becomes an event of the step `idea`; an event of any other step that the `event` type does not list (such as a `runbook-*` step) is refused.
- Output: one line for each record type with its count.
- Each record holds the old id in `source.ref` as `questions.yaml#` and the id, with the source kind `tool`, and the time of the old record in `at`.
- Exit 0: done. Exit 1: the run folder already holds `log.jsonl`; the old ledger does not parse; an old record maps to no type; an old event names a step it cannot map, with the list of the steps it found; nothing is written for that run, and standard error names the file or the entry. Exit 2: no run folder; no old ledger; a wrong call.
- It hides the map from the old entry forms to records, the order of the records and the links between them.

### The skill text

- The callers are the skills and commands of the plugin that an agent loads, and the owner who reads them. The files are `skills/context/SKILL.md` and the files of `skills/grilling/`, `skills/idea/`, `skills/build/`, `skills/slice-build/`, `skills/verify/`, `skills/owner-gate/`, `skills/inbox/`, `skills/chief-of-staff/`, `skills/research/`, `skills/prototype/` and `skills/domain-modeling/`.
- The names that the text uses: `context-record add`, `context-record answer`, `context-record check`, `context-print resume`, `context-print cards`, `context-print batch`, `context-print decisions`, `context-print autonomy`, `context-print name`, `context-print block`, `context-inbox read`, `context-propose transcript`, `context-artifacts transcript`, `context-search find`, `context-output draft`, `context-convert`, and the `event` kinds `thread` and `part`. The verify skill keeps the calls of `findings.py` that it has. The text names no `ledger.py` command, no `questions.yaml`, no `run.yaml` and no `idea-to-code:ledger`.
- A caller must know the order of a step: `context-print resume`, an `event` `started`, the work, the net and the batch where the step has them, an `event` `ended` or `stopped`.
- The text hides the type files, the replay and the form of a record: it points at `idea-to-code:context` for them.

### The tree-check rule

```text
python3 -I -B maintainer/check_tree.py [--tree DIR]
```

- A check of its own, `check j`, beside check i. It fails on each line that names `ledger.py`, `questions.yaml`, `run.yaml` or `idea-to-code:ledger` in a file under `skills/`, `hooks/` or `docs/reference/`, or in `README.md`. In a `.py` file only the strings and the comments count, as check i reads them.
- Left out, as check i leaves out the migration files: the converter `skills/context/context-convert.py`, the migration guide `skills/setup/MIGRATE.md` and the migration program `skills/setup/migrate_config.py`.
- Output: one line `FAIL  check j  [<group>] <path>:<line>  <text>` for each hit, whose text names the name it found; exit 1 when the check fails. A kit with no hit prints the `PASS` line of check j.
- While this change is built, the check holds an allow list: the paths, each a file or a folder, that name the old tool when S14 adds the check. A hit under an allowed path is no failure. Each text-only slice takes the paths it cleared off the list, and S9 removes the list.
- It hides its pattern.

### The context commands

```text
context-print name --title <title> [--new] [--root <checkout>]
context-print block --run <run folder> [--after-pr <number>]
context-record add event --run <run folder> --kind thread [--name <thread name>] [--thread <thread id>]
context-record add event --run <run folder> --kind part --number <n> --of <total> [--after <change>]
context-record add critical --run <run folder> --behaviour <name> --criterion <criterion> --why <text>
```

- `name` reads no log. It accepts a title of at most 3 words and 24 characters, and prints its kebab form: folded to ASCII, in lower case, each run of other characters one dash, no dash at either end. With `--new` it also refuses a kebab form that a local or remote branch, an active change folder or a run folder of the project holds; an archived change folder does not count. `--root` is the checkout, by default the current folder. Exit 0 with the kebab form; exit 1 with the limit or the place that holds the name, a run folder written with `<home>/`, and no kebab form; exit 2 on a wrong call.
- `block` prints `> [!NOTE]` and one line: `> **Thread:** <name>` from the newest `thread` event that holds a name, else `> **Run:** <name of the run folder>`; then ` · **Part:** <number> of <total>` from the newest `part` event, and `, after #<number>` from `--after-pr` for a part above 1. Exit 1, printing nothing: a part above 1 with no `--after-pr`. Exit 2: no run folder, a wrong call.
- An `event` of the kind `part` holds `number` and `of` as whole numbers and `after` as the change before it. `context-record add` refuses with exit 1, writing nothing, a total below 2, a number out of 1 to the total, and a number above 1 with no `after`. The newest `part` event holds.
- An `event` of the kind `thread` is as changes 1 to 5 built it: `name` and `thread` are optional, so the Inbox reader can link a thread by its id alone.
- `critical` takes one of the four criteria, or a name that the test strategy document of the repo lists under `## Criteria of a critical behaviour`; the document is the one that `i2c.yaml` at the root of the current folder names. The record then holds `criterion_from` with the path of the document. Any other criterion: exit 1, the criteria it accepts on standard error, nothing written.
- The start script of the chief of staff, `skills/chief-of-staff/start_worker.py`, checks the name of a worker with `context-print name`, without `--new`.
- They hide the rules of the type files that hold the checks, and how the test strategy document is read; the core still names no type.

### The lead note

```text
context-record add lead --run <run folder> --phase verify --text <why> --file <path>:<line> --read-at <commit> --found-by <check> --debt <D<n>>
```

- The type `lead` keeps `text`, `file` and `found_by` (required) and `why_left` (optional), and gains the optional field `debt`: the id of its entry in the debt log. `read_at` (the commit at which the line of `file` was read) is required when `file` names a line (ends in `:<line>`, `:<first>-<last>`, `#L<line>` or `#L<first>-L<last>`); `context-record add lead` refuses such a file with no `--read-at`, exit 1, nothing written (q115). The type file stays at version 1, because no merged log holds a lead.
- A lead takes no status: its type file lists no state and no replay rule, so `context-record add status` on a lead exits 1, as on any type with no states. The debt log holds the state of a lead.
- `context-print resume` prints `Leads:` and one line for each lead of the run, in log order: `- <debt>: <text> (<file> at <read_at>)`, or `- <text> (<file> at <read_at>)` for a lead with no debt id; `(<file>)` alone for a lead with no `read_at`. It replaces `Open leads:`.
- Gone: the print `leads` (`--all`, `--cards`, `--out`), `context-output issue`, the match of a lead card in `context-inbox read`, and `lead_first_line` and `LEAD_CHOICES` of the core. A call of `context-print leads` or `context-output issue` exits 2 as a wrong call.
- Stays: `context-search find` reads a lead as any other type (its `text` and `why_left` are searched); `context-output draft`; `CONTEXT_GH`, which `context-artifacts` uses.
- It hides nothing new.

### The compaction hook

```text
python3 hooks/compaction.py pre | start | post
```

- Input: the hook JSON on standard input, as today. The three modes and their output are as today, with two differences: the text of `start` tells the agent to run `context-print resume`, and `post` saves the summary in the run folder whose log holds the newest `event` that names the session.
- Output and exit: nothing on a fault, exit 0 in every case.
- It hides the read of the log lines and the choice of the newest run.

### The capture hooks

```text
CONTEXT_BUDGET_FACTOR=<number> python3 skills/context/context-capture.py prompt | propose | stop | compact | end
```

- `CONTEXT_BUDGET_FACTOR` is a test setting, named as the other variables that the context commands read for tests (`CONTEXT_NOW`, `CONTEXT_GH`, `CONTEXT_MODEL`). A number above 1 multiplies each budget of `BUDGETS` in `skills/context/context-capture.py`, the budget of `stop` that the stamp after the proposer gets included. Unset, empty, not a number, or not above 1: the real budgets. The reserve of 0.3 s and the limit of the proposer stay as they are.
- No hook entry sets it, and the timeouts of `.claude-plugin/hooks.json` stay 5, 10, 10 and 2.
- No test of the capture hooks counts seconds (the owner's answer of 2026-12-17: a check of seconds cannot be reliable on a shared machine). A budget test runs an event with the variable unset on a fixture that holds more than the real budget reads, checks that the read was cut short (fewer records than the fixture holds) and whole, and runs the next event, with the factor 10, to check that it goes on with the read.
- It hides nothing new.

### The multi-choice card

```text
context-record add question --run <run folder> --kind multi --ask <text> --background <text> \
    --choice <label> [--detail <text>] ... --recommended-picks <label> ... [--predicted-picks <label> ...] \
    [--why <text>] [--scope <scope>] [--opened-by <id>] [--replaces <id>] [stakes, stopped, holds up]
context-record answer <question id> --run <run folder> (--by owner | --delegated) \
    (--pick <label or letter> ... | --other <text>) [--why <text>] [--quote <text>]
context-print cards --run <run folder> [--chat]
context-print decisions --run <run folder> [--out <file>]
context-inbox read --run <run folder> [--data-dir <folder>] [--budget <seconds>]
```

- A card is a `question` of the kind `multi`. The type `question` gains the sub-field `choice.detail` (one line, a card only) and two list fields, `recommended_picks` (required on a card) and `predicted_picks`: each holds labels of `choice`, or `None of these` alone. The type `answer` gains the list field `picks`, in the same form, the field `note` and the optional field `doubt` (the agent's doubt about an answer that the agent gave; `note` holds only the owner's words; `context-record add answer --doubt` writes it; q116): the owner's note from the Inbox, verbatim, on an answer of any kind of question (single, multi or text), the name that Plannotator gives it (the owner's answer of 2026-12-17). `why` stays the reason: the reason of a chat answer, of a delegated answer or of a rule. Both type files stay at version 1, because no merged log holds a record of them.
- The label `None of these` stands in one place, the type file of `question`, and no box holds it: the prints add it as the last box.
- `add question` refuses, with exit 1 and nothing written: on a card a `pro`, a `con`, a `recommended`, a `predicted`, or no `recommended_picks`; a box labelled `None of these` in any case; a label that holds ` — `, the dash with a space on each side that the Inbox reads as the start of the detail; two boxes with one label; a pick that is no label; `None of these` beside another label; and a `detail` or a picks field on a question of another kind. A question that replaces a card is a card.
- `answer` on a card takes `--pick` once for each ticked box (a label as written wins over a letter), or `--pick none` alone, or `--other`. It writes `picks` in the order of the boxes. It refuses with exit 1: `--choice` on a card, `--pick` on another kind, `--by agent` with no `--delegated`, `--by rule`, `none` beside a box, a pick that names no box (the labels listed). The quote of an owner answer is needed as for any answer; a why is not: the `lacks` rule reads `choice`, which an answer of a card does not hold. `answer` takes no `--note`: the note comes only from the Inbox.
- The `lacks` rule of `needs_why` in `question.yaml` names two fields, `lacks: [why, note]`: an owner answer that picks another label than the recommended one and holds a why or a note needs no why. The core reads `lacks` as one field or a list of fields, any of which meets it, as a general rule of the type files.
- `cards` prints an open card that has no status `sent` as a `:::question-multi` block: the ask, the background, `- [ ] <label>` or `- [ ] <label> — <detail>` for each box, `- [ ] None of these`, a blank line, `Recommended: <labels>` (`A`, `A and B`, `A, B and C`, the form that #73 tried against the real Inbox), `Why:`, `Stakes:`, `Stopped:`, `Holds up:`, then `:::`. The chat form letters the boxes `a.`, `b.`, ..., puts the detail on the line under its box, `None of these` last with no letter, `Recommended:` and `Why:`, and ends with the line `Answer with the letters of the boxes to tick, or with none.` The key on standard error covers cards and questions alike.
- `decisions` prints a settled card as a decision: Decided and the quoted line hold the picks with `; ` between two, or `None of these`, or the words of `other`; a `**Note:**` line holds the note, or `The owner gave no note.`, and a `**Why:**` line stands only when the answer holds a why; `**Not picked:**` lists each box not picked, with no con. Any other decision whose answer holds a note carries a `**Note:**` line after its `**Why:**` line. A card is a decision of the agent only when an answer of the agent settled it, which only a converted old run holds; `## Least confident` lists such a card when that answer holds a doubt, and no other card. It lists each decision of the agent that holds a doubt and each question whose newest answer is by the agent and holds a doubt; such a doubt meets the refusal of the print when the run holds decisions of the agent and none of them holds a doubt.
- `read` matches a `:::question-multi` card by its first line, as any card. A sent answer with ticks writes `answer` by `owner` with `picks`; `None of these` alone gives `None of these`; words with no tick give `other`; the note gives `note` and `quote`, and no `why`. The reader writes the note of an answer of every kind to `note` in the same way, and the `text` of a `late-answer` from it. `None of these` beside a box, or a ticked label that is no box, writes a `status` `fault` (part `inbox`, `card`, `why` the cause), no answer, and exits 1; the card stays open. A late answer of a card compares its picks with the settled ones as a set.
- The `second_look` rule compares the answers of a card as the set of their picks.
- `context-convert` maps an old entry of the kind `multi` to a card: options to boxes with `details`, recommended and predicted letters to labels, an answer list to `picks`, and an empty list to `None of these`.
- They hide the rules of the type files that hold the checks: the core names no type, and a rule that the type file cannot state yet is a general rule of the type files.

### The config key

```text
python3 skills/setup/migrate_config.py --root <folder> [--set <key>=<value> ...] [--dry-run]
python3 skills/setup/check_config.py ...
```

- The migration program takes a file of the version before to the capture version: it writes the new version on the line of the version and keeps each other byte. It needs no value. Its exit codes are those of `MIGRATE.md`: 0 current or migrated, 1 cannot migrate, 2 no `i2c.yaml`, 3 a value is needed.
- The check script accepts the key `global.capture.proposals` with the values `confirm`, `direct` and `off`, and refuses another value, another key under `global.capture` and a `capture` that is no mapping. Change 4 makes the proposer and the hooks read the key; the key comes into the check script here, with its version, because the repo raises the version with each key that the check script accepts.
- The version stands in four places that agree: `CURRENT_VERSION` of the check script, the last entry of `STEPS`, the last section of `MIGRATE.md` and the first line of `examples/i2c.yaml`; the record is `maintainer/fixtures/setup-version/<n>/`.
- It hides how the program writes the file.

## Libraries

Settled at Program design.

none. The change adds no library and changes no version: the converter uses the standard library and PyYAML, which the repo already has.

## Docs

Settled at Slices and tests.

### New

- `docs/reference/README.md`: a section on the log, in place of the section on the ledger: what a record is, where the log lives, the commands, the prints, the hooks and the note of a lead, and what is committed.
- `docs/reference/setup.md`: the key `global.capture.proposals` with its three values and the config version that holds it.
- `skills/context/REFERENCE.md`: the prints `name` and `block`, the `event` kinds `thread` and `part`, and the criterion of a project's test strategy on a `critical` (S15); the multi-choice card in the types `question` and `answer`, in `add`, `answer`, `cards`, `decisions` and the reader (S17); `CONTEXT_BUDGET_FACTOR` in the table of environment variables and in the budgets of `context-capture` (S18).

### Changed

- `docs/reference/idea.md`: the grill, the claims, the critical marks, the second look and the write stage now use the log and its prints. Search for `ledger`, `questions.yaml`, `run.yaml`, `claims check`, `critical add`, `keep` and `decisions`.
- `docs/reference/build.md`: the stop on a design flaw and the fix round write questions to the log. Search for `ledger entry` and `event`.
- `docs/reference/ship.md`: the note box of a pull request comes from `context-print block`, and the stops and the end of Ship are `event` records. Search for `ledger.py block` and `ledger.py event`.
- `docs/reference/verify.md`: the section `Leads in the context log` from change 5 says that the debt log is the one list of leads, and that the session writes a note, `context-record add lead` with `--debt`, for each lead and each item outside the change that gets a debt entry. The leads print, the lead cards, the issue text and `docs/leads.md` go from it. Search for `context-print leads`, `--cards`, `context-output issue`, `docs/leads.md`, `planned` and `sent`.
- `README.md`: the skills table, the count of method skills, and the row of `examples/`. Search for `ledger` and `questions.yaml`.
- `docs/design/context-system.md`: its status line says that the system is built and converted, and its parts on leads say the debt log and the note: the flow `Verify records leads and lists them`, the print `leads`, `context-output issue`, the files in the repo and decision 18. Search for `lead`.
- `GLOSSARY.md`: one entry **Lead**, the entry of the Verify change, with one sentence on the note in the run's log (task 16.2).
- The key table of the `global` block lists `global.capture.proposals`. Search the docs for `global.autonomy` and `global.compaction_hooks` to find each table: `skills/setup/CONFIG.md`, `examples/i2c.yaml`, `docs/reference/optional-parts.md`.

### Retired

- `ledger.py`, `questions.yaml`, `run.yaml`, `idea-to-code:ledger`, the question ledger, `claims check`, `ledger lint` and `critical add` of the old tool.
- `context-print leads`, `context-output issue`, the lead cards and `docs/leads.md` of change 5.

### Removed

- `examples/questions.yaml`: the example of a question ledger has no subject left.
- `maintainer/designs/question-ledger.md`: the older design note of the ledger.

## Slices

The build runs the open slices in the order of their Depends on lines, which differs from their numbers: S18, S17, S8, S12, S9, S10, S11. S1 to S7 and S13 to S16 are built.

### S1: A run at work resumes from its converted log

Delivers: compaction-hooks: "The text after a compaction", "A worker loads its rules first", "The session has a name", "The session has no name", "A session of a run is compacted", "Two compactions of one session", "Several runs name the session", "A session with no run", "A run from before the session field"; context-convert: "A run with a ledger and a run file", "A converted log passes the check", "A converted run resumes", "The idea of a ledger", "An open question", "A started and an ended event"; context-skills: "The skill names each rule".
Seam: The converter; The compaction hook; The skill text
May affect: maintainer/test_compaction_hooks.py
Depends on: none
Done when: a fixture run folder with an old ledger and run file converts into a log that `context-record check` accepts and `context-print resume` prints, and the compaction hook finds that run by its log.
Evidence: ../context-core/evidence/01-ledger-today/README.md (the map from each old form to a record: section 1 of it); ../context-core/evidence/03-parallel-work/README.md (the config versions and the run folder names that other changes hold).

### S2: The converter maps every old form

Delivers: context-convert: "Every old entry has its record", "An event of an old step", "A ledger with older wordings", "A settled question", "An answer in the owner's words", "A delegated answer", "A rule answer", "The fields that no reader used", "A choice of the agent", "A choice by a rule", "A sent question", "A replaced entry", "A dropped entry", "A kept entry", "An entry that waits for a second look", "A claim of each mark", "A mark that stands", "A mark that the owner dropped", "A stopped event with its note", "The session of an event", "A run with an autonomy", "A run with no autonomy".
Seam: The converter
May affect: none
Depends on: S1
Done when: each old form of an entry, a claim, a mark, an event and the autonomy has a fixture, and the converter turns it into the records of the map.
Evidence: ../context-core/evidence/01-ledger-today/README.md (the data model of the old ledger: the fields of an entry and the dropped ones).

### S3: The converter refuses what it cannot convert

Delivers: context-convert: "An event of a step it cannot map", "The old id in the source", "The old time in at", "The old files stay", "The Inbox saves are left out", "A second conversion", "A ledger that does not parse", "A record that maps to no type", "A dry run", "No run folder", "No ledger", "A ledger in the change folder", "A path in an old field".
Seam: The converter
May affect: none
Depends on: S2
Done when: the converter refuses a second run, a ledger that does not parse and a record that maps to no type with exit 1 and no write, and leaves each old file as it was.
Evidence: none.

### S4: The grill files use the log

Delivers: context-skills: "The prose files of the grill restate no form", "A question is written before it is shown", "A choice of the agent is a decision", "An answer typed in the chat", "A want or a correction said plainly"; evidence-for-writers: "A note that a slice rests on", "A note that no slice names", "The files of a runnable check", "The folder of a library check", "The note stays as it was written", "One claim is not confirmed", "The field leaves the claim out", "The second pass on a claim that was not confirmed"; question-ledger: "A claim checked in the code", "A claim settled by a side step", "An unknown before its lookup", "A question with its background", "A question with no background", "The first question of the grill", "The write stage moves no log", "The run folder is renamed", "No skill names the old path", "The write stage in a new session", "Several runs wait for the write stage", "The grill asks a question", "A hand edit", "The path holds after the move", "The source did not change", "The source changed and the claim holds", "The mark changed", "The owner explains the pick", "The owner picks another option and gives no reason", "An open entry holds the write stage back", "All entries are settled", "The owner resumes", "The owner takes a new name", "A ledger id in the design", "The Idea phase ends", "A claim for a modified requirement", "A refine after a changed claim", "A refine after a design-flaw stop", "A choice of the agent is kept", "A marked choice holds the write back", "An answer of the owner goes back to the owner", "The same answer ends the second look", "The plan commit holds the decisions file", "An answer in the build changes the file", "A question that an answer opened", "An entry of the write stage names its parent", "A seam has the scope of Architecture design", "A seam entry from before"; run-autonomy: "The value is read", "The value is set"; run-folder: "A second session starts on the same run", "A session ended without an event", "Verify has passed", "The Idea phase starts a run", "A decided change starts a run", "Session in a linked worktree", "Two checkouts with one folder name", "The run folder is outside the checkout", "A grill in a checkout", "The write stage on the default branch", "The Idea phase ends", "The Idea phase waits at the plan gate", "The file parses after each write", "An old run is resumed"; side-steps: "Two research runs at once", "The report of a side step", "The grill goes on during research", "Two UI prototypes", "An assumption shows up in the write stage", "A finding overturns a settled entry", "A side step of the grill", "A side step before the write stage has moved the ledger", "A side step after the write stage has moved the ledger", "Background reading in the grill", "A temporary note is cited later", "Research with no run"; unknowns: "An idea with a written assumption", "A topic with no claim", "Nothing is unknown", "A decided small change", "The guess comes first", "The lookup settles the guess", "A fact learned by a read", "A new unknown in the write stage".
Seam: The skill text
May affect: maintainer/test_skill_links.py
Depends on: S1; S14
Done when: the tree check passes, and its check j allows no path under `skills/grilling/`, `skills/research/`, `skills/prototype/` or `skills/domain-modeling/`; verify's reader finds each scenario of the Delivers line in the text of those four folders.
Evidence: ../context-core/evidence/01-ledger-today/README.md (the consumer matrix: which grilling files call which ledger command, and at which step).

### S5: The Idea command files use the log

Delivers: context-skills: "The write stage checks first", "The write stage prints the decisions", "The write stage checks the change folder", "The log stays in the run folder"; idea-phase: "The grill writes no file of the checkout", "The grill of a refine writes the ledger of the change", "An open entry holds the write back", "A settled ledger starts the write", "A marked entry holds the write back", "A small decided change", "A run that stopped in explore", "A parked change is refined", "The agent made choices of its own", "Every decision was the owner's", "The text names every choice of the agent", "A behaviour that decides who may read a file", "A change with no critical behaviour", "A change of three parts", "No seam question after the cut", "Two real options", "One sensible option", "A decision that no test can see", "Every behaviour is caught", "The text names the four topics and their results", "A slice names a row", "A slice with tests at two interfaces", "A slice with no row", "A row for each part", "A behaviour that no test proves", "A plan with two critical behaviours", "The owner removes a mark", "The name is taken by an active change", "The name is free", "The write stage asks no name question", "A run of one change", "A run cut into several changes".
Seam: The skill text
May affect: maintainer/test_idea_skill.py
Depends on: S4; S15
Done when: the tree check passes, and its check j allows no path under `skills/idea/`; verify's reader finds each scenario of the Delivers line in the Idea command files: the write stage runs the checks, prints the decisions, moves no ledger and records the part of a cut run as a `part` event, and the name of a run is checked with `context-print name --new`.
Evidence: ../context-core/evidence/01-ledger-today/README.md (the consumer matrix rows of the Idea files and the twelve steps of the write stage).

### S6: Build, gates, Inbox, pull request and chief of staff use the log

Delivers: chief-of-staff: "A fresh chief of staff session", "A run with a log"; context-skills: "The first slice waits for the check", "A claim that changed", "A design flaw stops the build", "The fix round asks its question", "The plan gate reads the decisions print", "The owner corrects a critical mark", "A round of questions", "The thread is linked"; question-ledger: "No claim changed", "A claim holds after a new lookup", "A mark changed before the first slice"; slice-build: "A flaw in a decision of the plan", "A flaw that names no decision"; plannotator-inbox: "The Idea phase starts a thread", "The owner started the thread", "The name does not hold", "The run is renamed in the write stage"; pull-request: "The draft of a run with a thread", "Plannotator is off", "The box comes first".
Seam: The skill text
May affect: maintainer/test_skill_links.py, maintainer/test_tree_check_ship.py
Depends on: S5
Done when: the tree check passes, and its check j allows no path under `skills/build/`, `skills/slice-build/`, `skills/owner-gate/`, `skills/inbox/`, `skills/pr/`, `skills/debt/`, `skills/ship/` or `skills/worker/`, and not `skills/chief-of-staff/SKILL.md`; verify's reader finds each scenario of the Delivers line in the text of those files.
Evidence: ../context-core/evidence/01-ledger-today/README.md (the consumer matrix: which build, gate, Inbox and chief files call which ledger command).

### S7: A lead note names its debt entry and takes no state

Delivers: context-leads: "A lead is added", "A lead with no file is refused", "A status on a lead is refused", "The resume print lists the lead notes", "A resume with no lead".
Seam: The lead note
May affect: maintainer/test_context_leads.py, maintainer/test_context_output.py, maintainer/test_context_inbox.py, maintainer/test_context_print.py, maintainer/test_context_search.py
Depends on: S14
Done when: `context-record add lead` takes the field `debt`, a status on a lead is refused, `context-print resume` lists the lead notes under `Leads:`, and `context-print leads` and `context-output issue` exit 2 as a wrong call.
Evidence: none.

### S8: The features of the changes released meanwhile are ported

Delivers: context-skills: "A finding record of Verify", "A reader of the decisions print", "The runbook road".
Seam: The skill text
May affect: maintainer/test_skill_links.py, maintainer/test_tree_check_ship.py
Depends on: S15; S16
Done when: the list of task 8.1 names each file that a change released since the base of this change added or changed and that names the old tool, each such file is ported or has a section of its own, the tree check passes, and each feature on the list that runs code is ported by S15 or went to the owner; verify's reader finds each scenario of the Delivers line in the text.
Evidence: ../context-core/evidence/03-parallel-work/README.md (what the Build, Verify, Ship, workspace and reporting changes touch, and the points to keep stable).

### S9: The old ledger is removed

Delivers: context-skills: "The skill folder is gone", "The old tests and fixtures are gone", "The skills hold no old call"; plugin-release: "CI has no plannotator", "A local run with plannotator" (held by the test of the real `plannotator` that change 3 wrote in `maintainer/test_context_inbox.py`; this slice removes the old Inbox tests of the ledger).
Seam: The tree-check rule
May affect: maintainer/test_ledger.py, maintainer/test_ledger_inbox.py, maintainer/test_ledger_skill.py, maintainer/test_check_config.py, maintainer/test_compaction_hooks.py, maintainer/test_idea_skill.py, maintainer/test_tree_check_files.py, maintainer/test_reference_docs.py, maintainer/test_check_page.py
Depends on: S3; S12; S17
Done when: the folder `skills/ledger/`, the old ledger tests and their fixtures are gone, check j holds no allow list, the tree check passes on the kit and fails on a copy whose `skills/grilling/RUN.md` names `run.yaml`, and the whole suite passes.
Evidence: ../context-core/evidence/01-ledger-today/README.md (the list of every file that names the ledger, the tests, the fixtures and the specs).

### S10: The config version for the capture key

Delivers: config-migration: "A file of the version before", "A file with comments", "A trial run", "The guide holds the section", "The record lists the key", "The version is the next free one"; project-config: "Each value passes", "The key is absent", "Another value", "Another key under capture", "Capture is no mapping", "The key is in the list", "The workspace file states the key".
Seam: The config key
May affect: maintainer/test_setup_version.py, maintainer/test_migrate_config.py, maintainer/test_check_config.py, maintainer/test_setup_workspace.py
Depends on: none
Done when: the check script accepts each of the three values of `global.capture.proposals` and refuses any other, the migration program takes a file of the version before to the capture version with only the line of the version changed, the four places of the version agree in the tree check, and the record of the version lists `global.capture.proposals`; verify's reader finds the six parts in the last section of the migration guide.
Evidence: ../context-core/evidence/03-parallel-work/README.md (config versions 4 and 5 are taken by changes in flight, so this version is the next free one at the build).

### S11: One whole run on the new commands

Delivers: context-skills: "The trial record names each part".
Seam: The skill text
May affect: none
Depends on: S9; S10
Done when: no run at work on this machine is converted and the live trial ran in a scratch repo, and verify's reader finds in `evidence/trial.md` each of the six parts of the trial with its verdict.
Evidence: none.

### S12: The reference docs describe the log

Delivers: context-skills: "The reference docs name no old call", "The reference docs name the commands".
Seam: The skill text
May affect: maintainer/test_reference_docs.py, maintainer/test_reference_tree.py, maintainer/test_check_page.py, maintainer/test_build_site.py, maintainer/test_stage_maps.py
Depends on: S8
Done when: the tree check passes, and its check j allows no path under `docs/reference/` and not `README.md`; verify's reader finds that `docs/reference/README.md` holds the section on the log, and that no reference doc names the question ledger.
Evidence: ../context-core/evidence/01-ledger-today/README.md (the consumer matrix rows of the reference docs).

### S13: A test file that measures time runs alone

Delivers: test-runner: "A file that measures time runs alone". A fix slice, added during the build on the owner's answer (2026-12-17): the whole suite through `maintainer/run_tests.py` runs every test file at once, and under that load the three budget tests of `maintainer/test_context_capture.py` (change 4) see the hook stop early; the file passes alone.
Seam: The command line of the test runner, `python3 maintainer/run_tests.py`
May affect: maintainer/test_run_tests.py, maintainer/test_context_capture.py
Depends on: S1
Done when: the whole suite through `python3 maintainer/run_tests.py` passes on this machine with `maintainer/test_context_capture.py` in it, and a file marked to run alone starts only after every other file has ended.
Evidence: none.

### S14: The suite holds no word test and the tree check bars the old tool

Delivers: tree-check: "An old call in a skill", "An old file named in a hook", "The converter names the old files", "The migration guide names an old file", "A change folder names the old files"; context-convert: "A part of a cut run", "A block that no type holds". A fix slice, added at the refine after the build stopped at S4 on a design flaw (2026-12-17): the plan proved the skill text with tests that read the prose, which the plugin-release requirement "The suite holds no word test" forbids. S1 wrote one such test, `maintainer/test_context_skill_text.py`, and S3 refuses the `part` block of an old `run.yaml`, which becomes an `event` of the kind `part` by the owner's answer on the commands of the old tool.
Seam: The tree-check rule; The converter
May affect: maintainer/test_context_skill_text.py, maintainer/test_context_convert.py, maintainer/test_context_core.py, maintainer/test_tree_check_rules.py, maintainer/test_no_old_key.py
Depends on: S3
Done when: `maintainer/test_context_skill_text.py` is gone; the tree check passes on the kit with the allow list of check j, fails on a copy whose `hooks/compaction.py` names `run.yaml` and names that file and line, and passes on a copy whose converter or migration guide names `questions.yaml`; the converter turns the `part` block of an old `run.yaml` into an `event` of the kind `part`, and refuses a block that no type holds by its name.
Evidence: none.

### S15: The context commands take over the later commands of the old tool

Delivers: context-print: "A short run name", "A run name with other characters", "A run name of four words", "A run name too long", "A run name with no letter or digit", "The name of a branch", "The name of a run folder", "A free name", "The form only", "An archived change folder", "A run with a thread", "A part after the first", "The first part", "No thread", "A thread with no name", "A part with no number before it", "No run folder for the box"; context-log: "The thread is recorded", "The part is recorded", "A part out of range", "A later part with no part before it", "A total below two"; context-skills: "A departure of a writer", "A critical mark by a criterion of the test strategy", "A repo with no test strategy"; chief-of-staff: "The name has the wrong form", "A short title".
Seam: The context commands
May affect: maintainer/test_start_worker.py, maintainer/test_departures.py, maintainer/test_context_print.py, maintainer/test_context_record.py, maintainer/test_context_core.py, maintainer/test_context_inbox.py, maintainer/test_context_convert.py
Depends on: S14
Done when: `context-print name` and `context-print block` give the name check and the box of the old tool from the log, a `part` event out of range is refused, `context-record add critical` takes a criterion of the project's test strategy, the start script checks a name with `context-print name`, `maintainer/test_departures.py` runs on the context commands, and check j allows no path for `skills/chief-of-staff/start_worker.py`.
Evidence: none.

### S16: Verify notes each lead in the run's log

Delivers: context-skills: "A step starts", "A step ends", "A step stops", "A lead with a debt entry", "A finding that the run fixes", "A lead names its file and its finder", "A note is written once", "A report with leads", "A report with no lead", "No list in the repo".
Seam: The skill text
May affect: maintainer/test_skill_links.py
Depends on: S6; S7
Done when: the tree check passes, and its check j allows no path under `skills/verify/`; `GLOSSARY.md` holds one entry **Lead**; verify's reader finds each scenario of the Delivers line in the text of the verify skill and of `skills/context/SKILL.md`.
Evidence: ../context-core/evidence/01-ledger-today/README.md (the consumer matrix row of the verify skill).

### S17: The context commands record and print a multi-choice card

Delivers: context-record: "A card with three boxes", "A card that recommends no box", "A card with no recommendation", "A card with a pro", "A box for none", "Two boxes with one label", "A label with the dash of a detail", "A recommended pick that is no box", "None beside a box", "A detail on a question of one pick", "Two picks by letter", "No box", "A delegated answer of a card", "An answer of the agent on a card", "A choice on a card", "A pick on a question of one pick", "None beside a box in an answer", "A pick that names no box"; context-print: "A card among the questions", "The block of a card", "A card that recommends no box is printed", "A card in the chat form", "A card settled with two picks", "A card settled with none", "A card asked again", "A decision with a note", "No message text beyond the quotes"; context-inbox: "Two ticks and a note", "Only the box for none", "Words with no tick", "A tick that the card did not recommend, with no note", "A late card with the same ticks", "None of these beside a box", "A tick that is no box", "A sent pick becomes an owner answer", "A pick of another label with no note is written", "A pick of another label with a note"; context-log: "A card settled again with other picks", "A card settled again with the same picks", "A note on an answer", "A note meets the need of a why"; context-convert: "A card settled with two picks is converted", "A card settled with none is converted", "An open card is converted"; question-ledger: "A card answered with no note", "A card with its boxes"; idea-phase: "A card is written to the ledger first", "The next level waits for a card", "A card in the chat"; plannotator-inbox: "A built multi-choice card". Added on the owner's answer of 2026-12-17: #73 merged after this plan and added `ask --multi`, a multi-choice card, to the old tool, with tests; S9 removes the old tool, and a text slice cannot port code, so the context commands take the card over before S9. A one-call ask command (emil-jacero/idea-to-code#78) is out of scope. The owner's answer of 2026-12-17 adds the field `note` of `answer`: the ticks of a card are the picks and the owner's words are kept beside them, in `note`, on every kind of question; `why` stays the reason.
Seam: The multi-choice card; The converter; The skill text
May affect: maintainer/test_context_record.py, maintainer/test_context_print.py, maintainer/test_context_inbox.py, maintainer/test_context_core.py, maintainer/test_context_convert.py, maintainer/test_tree_check_old_tool.py, maintainer/test_skill_links.py
Depends on: S15; S18
Done when: a card is written, refused, answered with its picks, printed as a `:::question-multi` block and in the chat form, matched from a ticked Inbox card, printed in `decisions.md`, and converted from an old ledger, each by the context commands; the reader writes the owner's note of every kind of question to `note` and never to `why`, an owner answer against the recommendation that holds a note needs no why, and `context-print decisions` shows the note; check j allows neither `skills/idea/LEVELS.md` nor `skills/inbox/SKILL.md`, and the tree check passes; verify's reader finds each scenario of question-ledger, idea-phase and plannotator-inbox on the Delivers line in `skills/grilling/LEDGER.md`, `skills/idea/LEVELS.md` and `skills/inbox/SKILL.md`.
Evidence: ../archive/2026-12-17-idea-adr-and-glossary/evidence/01-multi-answer-shape/README.md (how the real Inbox returns the ticks and the note of a card); ../archive/2026-12-17-idea-adr-and-glossary/evidence/02-recommended-mark/README.md (the `Recommended:` line of a card that the Inbox reads).

### S18: The capture tests do not depend on a busy machine

Delivers: context-capture: "A widened budget reads every message", "With no factor the budget is the real one", "A factor that is not a number", "The timeouts stay", "A hook stops at its budget and writes nothing partial", "A slow gh at the stop event". A fix slice, added during the build on the owner's answer (2026-12-17): the tests of `maintainer/test_context_capture.py` that check what a hook records run under the real budgets (1 s for a prompt), so they fail when another session loads the machine; on 2026-12-17 the file failed twice in three runs, though S13 runs it alone. The tests that are not about the budget widen the budgets through a test-only variable. A second correction, on the owner's answer of 2026-12-17 to the tests that still failed beside a second suite (2.08 s against 2.0): no test counts seconds; a budget test checks that a slow read is cut short and goes on at the next event.
Seam: The capture hooks
May affect: maintainer/test_context_capture.py, maintainer/test_run_tests.py
Depends on: S13
Done when: `CONTEXT_BUDGET_FACTOR` widens every budget of `context-capture` and an unset or non-number value leaves the real ones; every test of `maintainer/test_context_capture.py` but the budget tests runs with the budgets widened, and the budget tests run with the variable unset; the timeouts of the hook config are 5, 10, 10 and 2; no test of `maintainer/test_context_capture.py` asserts an elapsed time; each budget test shows a read cut short under the real budget (fewer records than its fixture holds; at the slow `gh`, a mention left pending) and the next event going on with it; the file passes three runs in a row while a second whole suite runs beside it.
Evidence: none.
