## Context

The question ledger (`skills/ledger/ledger.py`, one file of about 2,000 lines) holds the Idea phase well and nothing else. Its form has 22 keys an entry, of which four have no reader, and it moves from the run folder to the change folder, so `--run` names two folders over the life of a run (`evidence/01-ledger-today/README.md`, `evidence/02-ledger-in-use/README.md`). The context system replaces it with an append-only log per run, outside the repo, read by replay. The whole design is `docs/design/context-system.md`.

This is change 1 of 6. It builds the base that the others use: the core library, ten of the fifteen record types, `context-record` and four of the six prints. It lives beside the old ledger. `skills/ledger/` and every skill stay untouched, and no skill calls a new command before change 6.

Risks:

- The type files are a public contract that old runs read. A type version may only add a field that is not required, or a value, so the first files must be right. The slices write them with the tests that use them.
- `check --change` reads the sections of `design.md` and the names of requirements. It must read the same form that this change is written in.
- The decisions print must keep today's sections and columns, because Build, Verify and Ship read them. A test compares it with an expected file made from the old print's headings.

## Goals / Non-goals

**Goals:**

- Record every question, answer and decision of a run in one log that a crash or a second writer cannot damage.
- Keep the record types as data, so that a new type is a new file and its tests.
- Give agents one command to write and one to print, with the exit codes of the old ledger.
- Keep every home path out of every record and every print.

**Non-goals:**

- The types `interaction`, `artifact`, `lead`, `proposal` and `confirm`, and the prints `batch` and `leads`. The replay and `check --settled` are general, so these types need no change of the core when their files come; the parts of `resume` that show them come with changes 2, 4 and 5.
- The commands `context-inbox`, `context-capture`, `context-propose`, `context-artifacts`, `context-search`, `context-output` and `context-convert`.
- Moving any skill, hook or test of the old ledger.

## Decisions

The decisions of the six changes of the context system are in `openspec/changes/context-core/decisions.md`; the design is `docs/design/context-system.md`.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The core library | Its Python API, in unit tests on temporary folders: append, replay, type check, a torn last line, two writers at once | A lost or doubled record, a torn line, a home path in a record | How a command reports the failure | none |
| The record command | Its command line on a scratch run folder: each record type, the refusals with exit 1 and 2, the output an agent reads | What agents call: options, output, exit codes | Nothing that the core tests do not hold | `git`, in a scratch repo, for `check --claims` |
| The prints | Their command line on fixture logs, compared with expected files: decisions, resume, cards; each print checked for no home path and no message text beyond the owner quotes it is meant to show | Content and the privacy mark | Layout taste | none |

## Interface sheet

Settled at Program design.

Every command is a Python script, `skills/context/<command>.py`, run as `python3 <plugin root>/skills/context/<command>.py`. Every command takes `--run <run folder>`, the full path that the lines of `skills/grilling/RUN.md` print. Every command ends with one of three exit codes:

| Code | Means |
| --- | --- |
| 0 | Done. |
| 1 | Refused, or a check failed. The files are unchanged. Standard error says why, one line per cause. |
| 2 | A wrong call (an unknown subcommand, type or option, a bad value form, a bad `--source`, an id that is no question) or a missing file or folder. |

### The core library

The commands call it; no skill does.

- `context_core.append(run, type, body, *, by, phase=None, source=None, about=(), at=None, guard=None) -> record`: checks and appends one record; raises `Refused` with the causes. It writes the whole line before it returns, and writes the rest again after a short write. `guard`, when given, is called under the append lock with the records the log holds then, and a problem text it returns refuses the append. `at` sets the time of the record, and the time part of its id, in place of the clock; only the converter of change 6 passes it, to keep the time of an old record.
- `context_core.read(run) -> (records, problems)`: every whole line, and each skipped line with its number and cause. Each line is decoded by itself, so a torn line that stops inside a character is one skipped line, `not UTF-8`, and the other lines still read.
- `context_core.replay(records) -> State`: the state of the run, by the rules of How a record changes. The rule is general: it follows any `about` link, sets on a record only a state that its type file lists, keeps a record waiting while its type file names a type it waits for and no record of that type names it, and lets a later record of the same type that names an earlier one update it. A new type is a new file, with no change of the core.
- `context_core.types() -> {name: TypeSpec}`: the loaded type files.
- `context_core.run_of_session(project_runs, session) -> run folder or None`: the run whose newest event names the session; when several do, the one whose event has the newest `at`.
- `context_core.model(prompt, text) -> str`: one call of the model command; raises `ModelOff` with no command.
- The files: `log.jsonl`, `log.lock` and the envelope of a record: `v`, `id`, `at`, `run`, `phase`, `type`, `type_v`, `by`, `source`, `about`, `body`. The envelope and the type files are a public contract: other tools and old runs read them.
- The home folder: the core rewrites a path under the home folder, as written in `$HOME` and in its resolved form (`os.path.realpath`), to `<home>/`.
- The environment: `CONTEXT_NOW` sets the time of a write, and a value that is not in the form `YYYY-MM-DDTHH:MM:SSZ` is refused, as is an `at` that is not; `CONTEXT_MODEL` names the model command.

It hides the lock, the line format, the newline repair after a torn line, the home-folder rewrite, the id form and the type check.

### The type files

One YAML file per type in `skills/context/context_core/types/`. The core reads every key below and names no type in its code. Its keys:

- `name`, `version`, `about` (the types its `about` may name, or `any`), `fields` (each with `type`, `required`, `required_when`, `required_unless`, `allowed`, `label_of`, `names`), `states` (the states a status may set on it).
- `state_field`, `part_field`, `part_states`: the type is a status. It sets the state in `state_field` on the records its `about` names, or notes the state of the part in `part_field`.
- `waits_for`: a record waits until a record of that type names it.
- `replace_field`: the field whose id names an earlier record of the same type that this one replaces (`replaces`).
- `run`: the type holds the events of a run. `run.phase` (`when`, the field values of a record that starts a step, and `field`, the field that names the step) gives the default phase of a new record. `run.session` names the field that holds the session id, for the run of a session.
- `replay`: a list of rules. Each rule has a `rule` (its kind) and names the list (`list`) or the map (`map`) of the replayed state that it fills. A list holds record ids in log order, and a map holds the newest value by record id. The kinds:
  - `open`: the record stays in the list while no record of a type in `until` names it, its newest state is not in `states`, and (with `replaced: true`) no later record of its type replaces it.
  - `lacks`: the record is in the list when the newest record of the type `of` that names it is by `by`, holds the field `field`, differs in it from this record's field `differs_from` (which is set), and leaves the field `lacks` empty.
  - `second_look`: the record is in the list when the record its field `link` names was replaced, and the newest replacement was settled by a record of the type `settled_by` whose label (the first set field of `label`) differs from the newest one on the replaced record (or that one had none); unless its newest state is in `states`, or (with `replaced: true`) a later record of its type replaces it.
  - `chain`: a record that holds the field `field` sets the map at the first record of its chain (the records of its type that name each other) to that value.

  An unknown kind refuses the load: `types()` raises an error that names the file and the kind. The first release holds these rules: `question` keeps `open_questions` (open until an `answer`, `dropped` or replaced) and `needs_why` (the newest answer by owner picks another label than `recommended` with no `why`); `decision` keeps `second_looks` (link `opened_by`, settled by `answer`, label `choice` then `other`, ended by `kept` or a replacement); `critical` keeps `critical` (open until `dropped`); `claim` keeps the map `marks` (field `mark`).
- `State` gives each list and map by its name as an attribute (`state.open_questions`), with every name that a rule of a loaded type file names, empty when no record fills it. It also gives `states` (id to the newest state a status set), `waiting`, `named` (id to the records that name it, by type, in log order) and `replaced_by` (id to the id of the newest record of its type that replaces it).

### The record command

```text
context-record add <type> --run <run folder> [--phase <phase>] [--by <by>]
                          [--source <kind>:<ref>] [--about <id>]... [--<field> <value>]...
                          [--body-file <file> | --body-file -]
context-record answer <question id> --run <run folder> --by owner|agent|rule
                          (--choice <label> | --other <text>) [--why <text>] [--quote <text>]
                          [--rule <name>] [--delegated] [--phase <phase>] [--source <kind>:<ref>]
context-record check --run <run folder> [--claims] [--settled] [--change <change folder>]
```

**add**

- `<type>`: one of the type files.
- `--<field> <value>`: one option per body field of the type, by its name in kebab case. A list field takes the option again for each item. In a group field, each sub-field binds to the group option before it: `--choice "A key in the service config" --pro "..." --con "..." --choice "A constant in the code" --pro "..." --con "..."`.
- `--body-file`: the body as one JSON object, from a file or from standard input. Field options and `--body-file` together are a wrong call.
- `--phase`: default, the step of the run's newest `started` event, or `none`.
- `--by`: default `agent`. A record by `owner` needs `--quote` or the `quote` field when its type has one.
- `--source`: default `chat:<session id>` from `CLAUDE_CODE_SESSION_ID`, else `tool:context-record`.
- `--about`: an id of a record that this one names. `opened_by` and `replaces` add their id to `about` by themselves.
- `add status --part inbox|proposer|capture --state off|fault`: a note on a part. Its `about` may name the records the note concerns, and sets no state on them.
- Output: the new id, alone on one line.
- Exit 1: a required field is missing; a value is not allowed; an `about` id names no record of the project, or a record of a type the type file does not allow; a status sets a state that the named record's type does not list; a `stopped` event has no note; a question has the same normalized first line as an open question of the run; a decision's `pick` or a question's `recommended` is not one of its labels; a `status` that names no record and no part.
- Exit 2: an unknown type or field; no run folder; a bad `--source` form; a body file that is missing or not a JSON object.

**answer**

- `<question id>`: an open question of the run, or one that needs a why.
- `--choice`: a label of the question, or the letter of the label in the chat form (`a` is the first).
- `--other`: the owner's own words, for an answer that is none of the labels.
- `--by`: required, unless `--delegated` is given. `--rule` is required with `--by rule`, and goes with `--by rule` only.
- `--delegated`: the agent answered for the owner under the autonomy rule. The answer is by `agent` with `delegated: true`; `--by` may be left out.
- `--quote`: required with `--by owner`.
- `--phase` and `--source`: the defaults of `add`.
- Output: the new id.
- An owner answer that picks another label than the recommended one with no `--why` is written; the exit is 0, with one line saying that the question needs a why.
- Exit 1: the question is settled, dropped or replaced; the label is not one of the question's; both or neither of `--choice` and `--other`; `--by owner` with no `--quote`; `--by rule` with no `--rule`, or `--rule` with another `--by`; `--delegated` with `--by owner` or `--by rule`.
- Exit 2: no such id in the run, or an id of a record that is no question; no run folder; a bad `--source` form.

**check**

- With no flag: every line parses, every record fits its type, every `about` id resolves, no home path. A torn last line is reported.
- `--settled`: no open question, no question that needs a why, no second look, no record that waits by its type file (a proposal, once change 4 adds its type).
- `--claims`: no claim whose source changed since its `read_at` commit (by `git diff`).
- `--change <change folder>`: no record id in any file of the change folder (every file, `decisions.md` too), with its file and line; each critical behaviour named in the requirements; the section order and the seam names of `design.md`, as the old `lint` read them (the sections only in a design that holds `## Slices`, and the `Seam:` lines only in a slice block, outside a code fence); `decisions.md` equal to its print.
- Output: one line per finding, with the record id or the file and line. Nothing when clean.
- Exit 0 clean; 1 with findings; 2 with no run folder or no change folder.

It hides the type registry, the replay and the rules of each check.

### The prints

```text
context-print resume    --run <run folder>
context-print decisions --run <run folder> [--out <file>]
context-print cards     --run <run folder> [--chat]
context-print autonomy  --run <run folder> [--repo <folder>]
```

- `--out`: write the print to the file in place of standard output.
- `--chat`: the lettered chat form, for the switch `global.plannotator` off.
- `decisions`: Critical behaviours is the block `### Critical behaviours` at the end of the section Product design. A decision that a status `kept` with a why names carries the line `**Kept:** <why>` after its `**Why:**` line, with the why of the newest such status.
- `decisions`: Least confident says `The agent made no decision of its own.` when no `decision` record of the agent stands; a delegated answer is no decision of the agent.
- `resume`: also prints the line `Autonomy: <value> (<source>)`, as `autonomy` gives it, with the current folder as the repo.
- `cards`: a question that holds `stakes`, `stopped` and `holds_up` gets the lines `Stakes:`, `Stopped:` and `Holds up:` after `Why:`.
- `cards`, Inbox form: standard output holds the message body; standard error holds one line `idempotency_key: <key>`, to pass to the send, so a repeated send is one message.
- `autonomy`: prints `<value> (<source>)`, where the source is `run`, `workspace`, `repo` or `default`. The workspace file counts only when it holds the block `workspace`; the repo file counts whatever blocks it holds.
- Exit 0: done; `cards` prints nothing when nothing waits. Exit 1: the print would hold a home path; `decisions` when the `decision` records of the agent hold no doubt. Nothing is written. Exit 2: no run folder; a folder of `--out` that does not exist.

It hides the replay, the layout of each print and the first line of each card.

## Libraries

Settled at Program design.

none

This change adds no library and changes no version. It uses the standard library and PyYAML, which the repo has.

## Docs

Settled at Slices and tests.

The commands are called by no skill until change 6, and the design of the system is already in `docs/design/context-system.md`. The reference docs learn the commands when change 6 moves the skills.

### New

none

### Changed

- `README.md`: the line for the context commands.
- `maintainer/check_tree.py`: check 9 counts the folder `skills/context/`.
- `docs/design/context-system.md`: the design of the system, corrected to the built core.

### Retired

none

### Removed

none

## Slices

### S1: A want is written and resumed
Delivers: A written record has the whole envelope; The run field holds the folder name; A want is added and its id is printed; The resume print shows the idea
Seam: The core library; The record command; The prints
May affect: none
Depends on: none
Done when: `context-record add want --idea` writes one line with the whole envelope into `log.jsonl` and `context-print resume` prints the idea from it.
Evidence: `evidence/01-ledger-today/README.md` (the old data model and the fields that the new form replaces)

### S2: The append keeps every record
Delivers: Two writers at once keep both records; A torn last line is not joined to the next record; A record is on disk when the append returns; A home path in a body is written as the home placeholder; A home path inside a list or a group is rewritten; A path outside the home folder is kept; An id has the id form; Ids sort by time; The clock is set by the environment; A given time takes the place of the clock
Seam: The core library
May affect: none
Depends on: S1
Done when: a test with two processes that append many records at once finds every record whole in the log, and a record with a home path is written with `<home>/`.
Evidence: `evidence/02-ledger-in-use/README.md` (the hand edits and home paths that the old tool let through)

### S3: The simple types and the type check
Delivers: An unknown type is refused; A missing required field is refused; A value that is not allowed is refused; A record that fails its check leaves the log unchanged; An about id that names no record is refused; A status that sets a state the record's type does not list; An about id of another run resolves; A note on a part; A part note with a state of a record; A part note that names a record sets no state; An unknown subcommand; No run folder; A refusal leaves the files unchanged; Each simple type is added; A list field takes the option again; A body file gives the body; Options and a body file together are a wrong call; A body file that is not an object; An unknown type is a wrong call; An unknown field is a wrong call; A bad source form; The phase defaults to the step of the newest started event; The source defaults from the session; A record by owner needs a quote; A stopped event needs a note; An about id that names no record; The command refuses a state the type lacks
Seam: The core library; The record command
May affect: none
Depends on: S2
Done when: each of the types `want`, `like`, `correction`, `claim`, `critical`, `event` and `status` is added by its command line and a record with a missing field or a value that is not allowed is refused with exit 1 and no change to the log.
Evidence: `evidence/02-ledger-in-use/README.md` (which fields agents used and which refusals they met)

### S4: Questions, answers and decisions
Delivers: The ten type files load; An about id of a type that is not allowed is refused; The links add to about; A question with a group of choices; A choice with no label; A recommended label that is no choice; A pick that is no choice; A text question needs no choices; A decision of the agent is recorded
Seam: The core library; The record command
May affect: none
Depends on: S3
Done when: a question with two groups of choices, an answer and a decision are written by their command lines, and the ten type files load.
Evidence: `evidence/02-ledger-in-use/README.md` (the fields of a question that a reader reads: ask, background and choices)

### S5: Replay
Delivers: A bad line is skipped and reported; A newer type version is read and reported; A new type file needs no change of the core; A record waits until a record of the type it waits for names it; An open question is open until an answer names it; A dropped question is not open; A replaced question is not open; A pick of another label with no why needs a why; A later answer with a why settles the need; A decision waits for a second look; A kept status ends the second look; A later decision ends the second look; A claim that names an earlier claim updates it; A critical mark holds until a status drops it; A second open question with the same first line
Seam: The core library; The record command
May affect: none
Depends on: S4
Done when: a replay of a fixture log gives the open questions, the questions that need a why, the second looks and the critical marks that the rules of How a record changes give.
Evidence: `evidence/02-ledger-in-use/README.md` (the second look that marked the owner's own answers, and what it must not do)

### S6: The answer command
Delivers: A chat answer settles a question; A letter picks a label; Own words answer a question; A pick of another label with no why; Both or neither of choice and other; A label that is not the question's; A settled question is refused; No such question; A rule answer names its rule; A delegated answer is by the agent
Seam: The record command
May affect: none
Depends on: S5
Done when: `context-record answer` settles an open question by label, by letter or in the owner's words, and refuses a settled question with exit 1.
Evidence: `evidence/02-ledger-in-use/README.md` (the answers that agents typed in by hand and the refusals they met)

### S7: Check of the log
Delivers: A clean log; A bad line and a torn last line; A record that does not fit its type; A home path in a record; An about id that does not resolve; Settled finds an open question; Settled finds a question that needs a why; Settled finds a second look; Claims finds a changed source; A claim whose source did not change
Seam: The record command
May affect: none
Depends on: S5
Done when: `context-record check`, `check --settled` and `check --claims` exit 0 on a clean log and exit 1 with one line per finding on a log with each fault.
Evidence: `evidence/02-ledger-in-use/README.md` (the check findings that the old tool made, and the claims feedback loop)

### S8: The resume print
Delivers: A later wording of the idea replaces the earlier; The last event and its note; Open questions with where each was sent; Decisions with their why and the second looks; Linked threads; A resume of an empty run; A resume leaves the log unchanged
Seam: The prints
May affect: none
Depends on: S1; S5
Done when: `context-print resume` on a fixture log gives the output of an expected file.
Evidence: `evidence/02-ledger-in-use/README.md` (what a resumed session reads first: events and their notes)

### S9: The autonomy print
Delivers: The run wins; The workspace file wins over the repo file; The repo file; The default; A file above that is another repo
Seam: The prints
May affect: none
Depends on: S1
Done when: `context-print autonomy` prints the value and source of the order run, workspace, repo, default on fixture folders.
Evidence: `evidence/01-ledger-today/README.md` (the order of the old `autonomy show`)

### S10: The decisions print
Delivers: A settled question under its scope; A decision of the agent under its scope; Least confident lists the doubts; Critical behaviours; A replaced question is not printed as a decision; Agent decisions with no doubt; The print shows no record id; The print goes to a file; No message text beyond the quotes
Seam: The prints
May affect: none
Depends on: S5
Done when: `context-print decisions` on a fixture log gives the output of an expected file with today's sections and columns, and exits 1 on agent decisions with no doubt.
Evidence: `evidence/01-ledger-today/README.md` (the sections and columns of the old `decisions.md`)

### S11: The cards print and the home path refusal
Delivers: One block for each open question not yet sent; The block holds the form of the inbox skill; The idempotency key; The chat form; Nothing waits; A text question; A print that would hold a home path
Seam: The prints
May affect: none
Depends on: S8; S10
Done when: `context-print cards` prints one block for each open question not yet sent with an idempotency key on standard error, and each print exits 1 and writes nothing when its output would hold a home path.
Evidence: `evidence/02-ledger-in-use/README.md` (the old cards that no session used, and why)

### S12: Check of a change folder
Delivers: A record id in a change file; A critical behaviour with no requirement; Sections out of order; A seam name that is no row; A decisions file that differs from its print; A clean change folder; No change folder
Seam: The record command
May affect: none
Depends on: S7; S10
Done when: `context-record check --change` exits 0 on a clean fixture change folder and exits 1 with one line for each of the five faults.
Evidence: `evidence/01-ledger-today/README.md` (what the old `lint` found)

### S13: The run of a session and the model call
Delivers: The run of a session; No run for a session; A later event of another session takes the run; The text goes on standard input; No model command
Seam: The core library
May affect: none
Depends on: S2
Done when: the lookup of a session id returns the run folder whose newest event names it, and the model call passes text on standard input to a stub command with no shell.
Evidence: none

### S14: A line separator inside a text keeps its record
Delivers: the corrected behaviour: `read` splits `log.jsonl` only at the newline character, so a record whose text holds a raw U+2028 or U+2029 (which the append may write inside a JSON string) is read as one record, with its text unchanged and no problem reported.
Seam: The core library
May affect: none
Depends on: S5
Done when: a log of two records, the first with a body text that holds a raw U+2028 and a raw U+2029, reads as two records with no problem, and the first keeps both characters in its text.
Evidence: none
