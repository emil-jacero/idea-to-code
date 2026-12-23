# The context system

**Status:** design settled with the owner in the run `ledger-system`, 2026-12-12. The system is built
and converted: six changes built it, and the sixth, `context-reconcile`, moved every skill and hook
from the question ledger to the commands below, built `context-convert` (proven on copies and in a live
trial in a scratch repo; a run at work is converted later, when it resumes on the released plugin),
removed the old ledger and tried a whole run live. The commands are in
`skills/context/`, and [`skills/context/REFERENCE.md`](../../skills/context/REFERENCE.md) is the
reference of every record, field and command. The parts below describe the design; where a part says
that a later change adds something, the six changes of [The six changes](#the-six-changes) have
added it. The leads of Verify have one list, the debt log of the project, and a note in the log of
the run for each ([Verify records leads](#verify-records-leads)). The later change `message-tool`
added the command `context-send` and the record type `stage`: a session no longer types the messages
of a run, and the log holds the stage of the run ([The sender: context-send](#the-sender-context-send)).

The context system keeps everything a run must not lose: every question, answer and decision of the
owner or an agent, every interaction of the owner in the Plannotator Inbox, every finding that Verify
leaves open, and the place of every artifact that a message or a session names. It records each of
these as one line in an append-only log per run, outside the repo. Small commands write the lines,
read the Inbox, run as hooks and print what a reader needs: a resume of the run, the decisions of a
change, the cards of a question round and the leads that Verify noted. The owner's own name for it is
External Context. It replaced the old question ledger (a tool, a ledger file and a run file, all removed by change 6),
and it prints the `decisions.md` of a change from the log. It builds on the ideal design in
[The capture system](capture-system.md).

## Why

The owner relies on External Context "to make sure information is not lost during the sessions".
And the records are the ground for what comes next: the owner names this overhaul, and the choice to
record everything, "a prerequisite for building a skill to Analyse and Learn so that future runs are
improved". So the system keeps raw material as well as prints: every record, and the raw Plannotator
thread of each run, for a later Analyse and Learn skill to read. That skill is not part of these six
changes.

Five requirements follow, each in the owner's words or from the owner's answers.

- **Resume after a week.** A session can stop halfway through the Idea phase for a week. The new
  session must find everything important recorded. Before the system, a resumed session read a run file, the
  old ledger and its memory, and much of what the owner said outside a question card is gone.
- **Every question, answer and decision.** All decisions made by the owner or an agent must be
  recorded, and all questions with their answers. The old ledger held the Idea phase well, but
  the agent's choices in Build and Verify were not written: in three changes the prototype read, no
  ledger held a single choice by an agent.
- **The Inbox, captured.** The owner works in the Plannotator Inbox: answers, notes, reactions,
  comments on message text, annotations of files, review verdicts. Before the system, only answers to question
  cards reached the ledger, and only when an agent pastes message ids into it by hand. The owner wants
  the log read from Plannotator directly, with no wrapper to write or maintain.
- **Leads.** Verify must have a way to report every finding that it did not act on. The owner calls
  these leads, or tech debt. The debt log is the one list of them, so the owner chooses what to do
  with each there; the log of the run holds a note of each, so a later session of the run sees it.
- **Artifacts, metadata only.** When a message names an artifact (an attachment, a URL, a path, a
  commit, a pull request, a claude.ai artifact), the system records where it is and where it was
  named. It never records the content.

Two more wishes shape the form. The owner wants tooling that is "more generalized and expandable",
so the system grows by adding record types, not by rewriting a tool. And the owner wants it
designed and built in parallel with the Build, Verify and Ship changes, then reconciled with them
once Ship is released.

## The system in one picture

```text
 INPUTS                         CAPTURE                                  THE LOG
 -----------------------        -------------------------------------    ----------------------------
 owner in the chat      ---+--> the agent writes      (context-record)   <home>/.i2c/runs/<project>/
 owner in the Inbox        |    the Inbox reader      (context-inbox)      <run>/log.jsonl
 the agent's choices       +--> hooks and proposer    (context-capture,      one record per line,
 Verify's open findings    |                           context-propose)      append only, replayed
 artifacts that are named  |    the transcript net    (context-propose)  <run>/inbox-cursor.json
 the session transcript ---+--> the artifact extractor (context-artifacts)
                                                                                  |
                                                                                  v
 DELIVERY                                       PRINTS AND OUTPUTS
 ---------------------------------------        ----------------------------------------------
 a resumed session reads the resume print  <--  context-print   resume, decisions, cards,
 the change folder gets decisions.md       <--                  batch, autonomy
 the owner answers the phase-end batch     <--  context-search  finds earlier records
 the drafts in captures/                   <--  context-output  drafts of rules, checks,
                                                                decision records, terms
```

The agent writes what it asks and decides. The reader and the hooks write what the owner does
outside the agent's turn. The proposer and the transcript net catch what neither wrote, and their
records wait for the owner's yes. Every reader reads the log through a print.

## The record

### The envelope

A record is one JSON object on one line of `log.jsonl`. Every record has the same envelope, and the
fields of its type sit in `body`, so a new type adds no envelope key.

| Field | Holds |
| --- | --- |
| `v` | The version of the envelope: `1`. |
| `id` | The id of the record, unique in the project. |
| `at` | The time of the write, in UTC, to the second. |
| `run` | The name of the run folder at the time of the write. |
| `phase` | `idea`, `build`, `verify`, `ship` or `none`: the step of the run's newest `started` event when the writer gives none. |
| `type` | The record type, one of the type files. |
| `type_v` | The version of the type file that the body fills: the version of the file, or an older one when the body lacks a field that the file requires from a later version (a question with no `tests` is written as version 2 under a type file of version 3). |
| `by` | `owner`, `agent`, `model`, `rule` or `tool`. |
| `source` | Where the record came from, as one string `<kind>:<ref>`: the kind (`chat`, `inbox`, `hook`, `transcript` or `tool`), a colon and the ref. |
| `about` | The ids of every record that this record names, in a list. |
| `body` | The fields of the type. |

The ref points at the place, never at the text:

- `chat`: the session id.
- `inbox`: the Plannotator id of the line's record (a message id; a card id `<message id>/<key>`; a
  message id and an attachment id after a `/`; an annotation id) and the Plannotator `seq` of the line
  after a `#`; the bare message id for the extractor's records of a message and the faults of its
  scan; `<file>/<sha256>` for a malformed line.
- `hook`: the hook event and the session id.
- `transcript`: the session id and the line of the transcript file.
- `tool`: the command that wrote it.

`about` holds every id that the record names. The body says the role of each one: an answer names
its question, a status names the record whose state it sets, a confirm names its proposal, a
question names the question it replaces in `replaces` and the record that opened it in `opened_by`.
A reader finds every link from the envelope alone.

### Ids

An id is `r-` and 12 lowercase base32 characters: the first ones from the time of the write, the
rest random. It is unique in the project without the lock, so a record of one run can name a record
of another run (a status of a lead found in an earlier run) by the bare id. Ids sort by time.

An id is for tools and agents. No print that the owner reads as prose shows an id where words do.

### How a record changes

A record never changes in place. A later record names the earlier one:

- An answer names its question; the question is settled.
- A status names a record and sets its state: a lead fixed, a question dropped, a critical mark
  dropped.
- A confirm names a proposal; the proposal counts, as the type the owner chose, or is dropped.
- A question with `replaces` replaces an earlier question.
- A claim that names an earlier claim updates it.

The state of a run is what a replay of its lines gives. Replay reads the lines in order and keeps
the newest word on each record. Its rule is general: it follows any `about` link of any type, a
status sets on a record only a state that the record's type file lists, a record whose type file
names the type it waits for waits until a record of that type names it, and a later record of the
same type that names an earlier one updates it. So a new type needs no change of the core.

Each rule below is data, not code. It stands in the type file of the type it is about, as a `replay`
rule (a kind, and the name of the list or the map of the replayed state that it fills), or as a key
such as `waits_for` and `replace_field`. The core knows the kinds of rule (`open`, `lacks`,
`second_look`, `chain`) and refuses to load a type file whose rule is of another kind. The
first release gives the rules of the question, the decision, the critical mark and the stage below, and the
claim rule above, in the files of `question`, `decision`, `critical`, `stage` and `claim`; the others come
with the type files of the later changes:

- A question is open until an answer names it, a status drops it, or a later question replaces it.
  An owner answer that picks a choice other than the recommended one and holds no why waits as
  "needs a why".
- A decision whose `opened_by` record was replaced, and whose replacement was settled with another
  answer, waits for a second look until a status `kept` names it or a later decision replaces it.
  The second look is computed from the links at replay and is never written as a mark.
- Each `stage` record goes into the list `stages`, in log order, and none leaves it. The record of the
  last id is the stage of the run: the resume print and `context-send` read it from that list, and a
  log with no `stage` record gives an empty list.
- A proposal waits until a confirm names it (its type file names `confirm` as the type it waits
  for). A kept proposal counts as a record of the confirmed
  type, by `model`, confirmed by the owner. A proposal with no confirm counts for nothing.
- A record by `model` written with `global.capture.proposals` set to `direct` counts at once.
- A lead takes no status. The debt log holds its state (open, picked, fixed or dropped); the note in the
  log names its entry in the debt log.
- A critical mark holds until a status `dropped` names it.
- An artifact record that names an earlier artifact record of the same place updates its state:
  the later stamp of a pull request or issue.

### The record types of the first release

Fifteen types in the first release (the change `message-tool` later added a sixteenth, `stage`, in the row at the end of the table), of which changes 1 to 3 build twelve; `proposal` and `confirm` come with change 4, and `lead` with change 5. Each type is one small data file in `skills/context/context_core/types/`: its name,
its version, its fields, which fields are required, the values each field allows, which fields hold
words that search reads, the types its `about` may name, the states a status may set on it, and its
replay rules. No name of a type stands in the code of the core. A new type is a new file and its tests.

A type version adds a field that is not required, or a value, or a field with `required_from` set to that
version, which a line of an older version need not hold. Any other change is a new type. So an old line
always reads under the newest file; version 3 of `question` added `tests` this way and kept the type name.

Required fields are in bold. Field names are `snake_case` in the body and `--kebab-case` on the
command line.

| Type | What it is | About | Body | States a status sets |
| --- | --- | --- | --- | --- |
| `question` | A question put to the owner, in the chat or the Inbox | The record that opened it; the question it replaces | **`ask`** (the first line of the card), **`background`**, **`choice`** (a group, each with **`label`**, `pro`, `con`; needed unless `kind` is `text`), `recommended` (a label), `why` (the reason for the recommendation, shown on the card), `kind` (`single`, `multi` or `text`), `stakes`, `stopped`, `holds_up`, `scope` (`product`, `architecture`, `program-design`, `flow` or `slices`), `opened_by`, `replaces`, `evidence` (paths of evidence folders), `predicted` (the label the agent expects), `tests` (the answers `new`, `shape`, `weight` and `fork` of the four tests of a question) with the part of each yes (`topic`, `shows`, `cost` and, on each choice, `leads`) | `sent`, `dropped`, `kept`, `withdrawn` |
| `answer` | The answer to a question | The question | **`choice`** (a label of the question) or **`other`** (the owner's own words), `why`, `quote` (the owner's words as said), `note` (the owner's note from the Inbox), `doubt` (the agent's doubt about an answer it gave), `rule` (when by `rule`), `delegated` (true when the agent answered for the owner under the autonomy rule) | none |
| `decision` | A choice that an agent or a rule made without asking | The record that opened it; the decision it replaces | **`ask`**, **`choice`** (a group, each with **`label`** and `con`), **`pick`** (a label), **`reason`**, `doubt` (what could make it wrong), `scope`, `opened_by`, `replaces`, `evidence`, `rule` (when by `rule`) | `kept` |
| `claim` | A fact that was checked | The claim it updates | **`claim`**, **`mark`** (`true`, `false` or `open`), **`source`** (a path with a line, a URL or a command), `read_at` (the commit it was read at) | none |
| `want` | What a change must do | The earlier want it rewords | **`text`**, `quote`, `idea` (true for the idea of the run) | none |
| `like` | Taste about how the work is done | none | **`text`**, `quote`, `applies_to` (paths, parts, roles or phases) | none |
| `correction` | The owner or a reviewer rejects what an agent made | The record it rejects, when it is one | **`text`**, `quote`, `of` (a path, a commit or a review), `applies_to` | none |
| `lead` | The note of a debt entry that a verify pass put in the debt log: a lead (a smell or a suggestion that cites no written rule), or a finding that the owner kept | none | **`text`**, **`file`** (a repo path, with `:<line>`, `:<first>-<last>` or `#L<line>` when known), `read_at` (the commit at which the line of `file` was read), **`found_by`** (the check, the review or the pass), `why_left` (why it was not acted on), `debt` (the id of its entry in the debt log) | none |
| `artifact` | One mention of an artifact, by its place | The artifact record whose state it stamps | **`kind`** (`attachment`, `url`, `path`, `commit`, `pr_or_issue`, `claude_artifact` or `other`), **`location`** (as written), **`normalized`**, `subkind`, `author` (`owner`, `agent`, `tool` or `session`), `in_fence`, `maybe_example`, `ambiguous`, `candidates`, `repo_assumed`, `exists`, `mtime`, `is_dir`, `repo` (`owner/repo`; left out for a `PR #N` or a hex word with no GitHub remote), `state` (of a pull request or issue: `pending`, `open`, `closed`, `merged` or `unknown`), `name`, `size`, `media_type`, `sha256` | none |
| `interaction` | What the owner did in the Inbox besides an answer | The question, for a late answer | **`kind`** (`reaction`, `comment`, `annotation`, `verdict` or `late-answer`), **`of`** (the Plannotator message, attachment or file with lines it is on, or the card of a late answer), `text` (the owner's comment or note), `words` (the words it is anchored on), `reaction` (the emoji or label), `verdict` (`approved` or `changes_requested`), `pick` (the label or the owner's words of a late answer) | none |
| `event` | A step of the run | none | **`kind`** (`started`, `ended`, `stopped`, `autonomy`, `rename` or `thread`), `step` (`idea`, `build`, `verify` or `ship`), `note` (required for `stopped`: what the run waits for), `session`, `value` (for `autonomy`: `step`, `run` or `chief`), `name` (for `rename` and `thread`), `thread` (the Plannotator thread id) | none |
| `proposal` | A record that a model proposes | none | **`type`** (`want`, `like`, `correction`, `decision`, `claim` or `unsure`), **`summary`** (one sentence), **`quote`** (the owner's words; for a choice of the net, the model's words for the agent's choice, or the summary when it gives none), `body` (the proposed body), `tags` (key nouns: skill, tool and option names), `general` (true when it reaches past the task), `may_repeat` (a mark that nothing writes yet; the batch print runs the search itself) | none |
| `confirm` | The owner's word on a proposal | The proposal | **`keep`** (true or false), `type` (the type it counts as, when the owner changed it), `output` (`none`, `rule`, `check`, `decision-record` or `glossary-term`), `why` | `drafted` |
| `status` | The new state of a record, or a note on a part | The record; for a part note, the records the note concerns, if any | **`state`** (one of the states of the named record's type, or `off` or `fault` for a part), `why`, `ref` (an issue, a commit, a message or a path), `part` (for a note on a part: `inbox`, `proposer` or `capture`; its `about` sets no state) | none |
| `critical` | A behaviour marked critical | none | **`behaviour`**, **`criterion`** (`money`, `lost-data`, `security` or `public-contract`, and after the reconcile pass the criteria of the project's test strategy), **`why`** | `dropped` |
| `stage` | The stage of its phase that a run has just started | none | **`name`** (one of the stages of the phase of the newest `started` event: the type file lists them for each phase, `allowed_by_phase`), `slice` (`S<n>`, the slice that a stage of the build works on), `session` | none |

An interaction and an attachment keep what Plannotator's own record keeps, field by field, minus any
content. The old ledger's fields that no reader used
(`predicted_outcome`, `observed`, `thoughts`, `leads_to`) are gone; `thoughts` fold into
`background`, and the `output` of a confirm takes the place of `leads_to`.

### Replay

The core reads `log.jsonl` line by line. A line that does not parse is skipped and reported, with
its line number. The reader takes the file as bytes, splits it at the newline byte and decodes each
line by itself, so a line that is not UTF-8 is one skipped line, with the cause `not UTF-8`, and the
other lines still read. A torn last line, from a write that a crash cut short, is the usual case, even
when it stops inside a character of more than one byte: the reader skips it when it does not parse
(a last line that is a whole JSON object with no newline is read as a record), and the next append
starts on a fresh line. A line whose `type_v` is newer than the
type file the reader has is read whole and reported.

No state is stored beside the log. Every print and every check replays.

## Where it lives

Each run has one folder, as today: `<home>/.i2c/runs/<project>/<run>/`, found by the lines of
`skills/grilling/RUN.md`. The context system adds these files to it:

| File | Holds | Written by |
| --- | --- | --- |
| `log.jsonl` | Every record of the run, one per line, append only | The core, for every command |
| `log.lock` | Nothing; an exclusive lock on it guards each append | The core |
| `inbox-cursor.json` | The last Plannotator `seq` that the reader consumed, the floor of Plannotator's `seq.json`, the size of each file it read, the Plannotator version, and `unscanned`, the ids of the messages kept for the extractor at the next read | `context-inbox` |
| `inbox/<thread id>.jsonl` | The raw thread: every Plannotator line (message, question, annotation, steps) that belongs to a linked thread (a question line belongs to the thread of its message), copied as it was read, in `seq` order, append only. Kept for the future Analyse and Learn skill; `context-inbox` reads it back only for the messages kept in `unscanned`, to hand each to the extractor from its newest line | `context-inbox` |

The other folders and files of a run folder stay as they are: `evidence/` (which the write stage
still moves into the change folder), `scratch/`, `captures/`,
`compactions/`, and the files that Build adds (`build-record.md`, `commands.jsonl`). A new run has no
ledger file, no hash file and no run file: its `log.jsonl` holds all of it.

The log never moves. The old ledger moved from the run folder to the change folder at the write
stage, so `--run` named two different folders over the life of a run. Now the run folder holds the
log from the first record to the last, and the change folder gets only a print. When the write stage
renames the run folder to the name of the change, the log goes with it, and an `event` of kind
`rename` records the old and the new name.

### What is committed

Only prints are committed:

- `openspec/changes/<change>/decisions.md`: the decisions print of the run, written by the write
  stage of the Idea phase, and again whenever Build changes a decision. It is archived with the
  change.
Nothing else of a run reaches the repo. The leads stay in the debt log of the project, outside the
repo, and a lead becomes a tracker issue only when the owner chooses it (`debt.py issue`).

### Privacy

The repo is public. Owner messages, transcripts and attachments hold private text and paths.

- The core writes every absolute path under the home folder as `<home>/...`, in every field of
  every record, both for the home folder as written in `$HOME` and for its resolved form (a home folder reached through a symlink). A tool that needs the file expands it again. So no record holds a home path, and no
  print can leak one.
- An artifact record holds the place and the metadata of an artifact, never its content and never
  the text around the mention.
- A committed print shows no message text except the owner quotes it is meant to show: the why of an
  owner answer and the quote of a confirmed record in `decisions.md`.
- Each print checks its own output for a home path before it writes. A print that finds one writes
  nothing and exits 1.

## The parts

Each part is one command file in `skills/context/`, beside the core package `context_core/` and the
skill text `SKILL.md` (which change 6 added). All commands share the core, so the record form cannot drift between them. The change `message-tool` added one more command, `context-send` ([The sender: context-send](#the-sender-context-send)), which sends the messages of a run.
Change 6 removed the old ledger folder.

The parts, by the names that the seam map of each change uses in its first cell and on each `Seam:`
line, word for word:

| Part | Its tests go through |
| --- | --- |
| The core library | Its Python API, in unit tests on temporary folders |
| The record command | Its command line on a scratch run folder |
| The Inbox reader | Its command line against fixture copies of Plannotator's JSONL, plus the real Inbox in a scratch data folder |
| The capture hooks | Each hook script fed stdin JSON fixtures, plus one live headless trial at verify |
| The proposer and the transcript net | Their command line with a stub model command |
| The artifact extractor | Its command line on fixture Inbox lines, a fixture transcript and a scratch git repo, with a stub `gh` |
| The search | Its command line on a fixture corpus with known repeat groups |
| The prints | Their command line on fixture logs, compared with expected files |
| The sender | Its command line against a stub of the program that sends, with fixture logs and change folders |
| The outputs | Their command line on confirmed records of a phase-end batch |
| The converter | Its command line on copies of old ledgers, and in a live trial in a scratch repo |
| The compaction hook | The hook script fed a fixture of a compaction event, finding its run by the log |
| The config key | The command line of `check_config.py` and `migrate_config.py` on fixture `i2c.yaml` files |
| The skill text | Unit tests that read the skills, plus one live trial of a whole run |

### The core library

**What it does.** The core holds the record form, the type registry, the append, the replay and the
checks. Every command writes and reads through it.

- **Append.** It takes an exclusive lock on `log.lock`, checks the record against its type file,
  writes the home folder as `<home>`, writes one whole line (the rest again after a short write), flushes it and syncs it to disk, and
  lets the lock go. An optional `at` gives the time of the record in place of the clock; only the
  converter uses it, to keep the time of each old record. An `at` or a `CONTEXT_NOW` that is not in the
  form `YYYY-MM-DDTHH:MM:SSZ` is refused, with a line that names it. When the file does not end with a newline (a torn last line), it starts the
  record on a new line. Hooks, sub-agents and the session can write at once; the lock makes each
  line whole.
- **Replay.** It reads every line, each decoded by itself, skips and reports a bad or non-UTF-8 line (a torn line that does not parse among them), and gives the state of the
  run by the rules of How a record changes. The rules come from the type files: the core has the
  kinds of replay rule and no code for one type.
- **Type registry.** It loads the type files with PyYAML and checks a body: required fields, allowed
  values, the types that `about` may name, the states a status may set. It refuses a type file whose
  replay rule is of a kind it does not know, with an error that names the file and the kind.
- **Run of a session.** It finds the run whose newest `event` names a session id, among the run
  folders of a project. The hooks use it to know which log to write.
- **The model call.** It runs the model command for the proposer, the net and the search: the
  command line comes from the environment variable `CONTEXT_MODEL`, split into words and run with no
  shell; the text goes on standard input, never on the command line. With no `CONTEXT_MODEL`, the
  command is `claude -p` with a small model and JSON output; with no `claude` on the `PATH`, the
  model is off.
- **The clock.** `CONTEXT_NOW` sets the time of a write in tests, as the old ledger's clock did. A value
  that is not in the form `YYYY-MM-DDTHH:MM:SSZ` is refused, with a line that names it, and nothing
  is written.

**Reads and writes.** `log.jsonl` and `log.lock` of a run folder; the type files.

**When it runs.** In every command.

**Libraries.** The standard library and PyYAML, which the repo has. No new library.

**Tested through.** Its Python API, in unit tests on temporary folders: append, replay, the type
check, a torn last line, two writers at once.

### The record command: context-record

**What it does.** It is the command an agent calls to write a record of its own choosing; `context-send` writes the questions of a round and the `stage` records (see its section). One subcommand, `add`, writes a
record of any type: the options of the type come from its type file, so a new type needs no new
code here, as long as its fields use the field types the core knows (`artifact` brought `integer`). `answer` settles a question with the checks an answer needs. `check` checks the log, and
the change folder against the log.

`check` took over three commands of the old ledger: `--settled` (no open question, no second look and no
waiting proposal), `--claims` (no claim whose cited source changed since its commit) and `--change`
(no record id in the change files, the names of critical marks in the requirements, the section
order and seam names of `design.md`, read as the old lint read them, and `decisions.md` equal to its
print).

**Reads and writes.** Reads the log; `add` and `answer` append one record each. `check` writes
nothing.

**When it runs.** Whenever the agent decides, records an owner's answer typed in the chat, asks a
question that no round sends (a question of a round is written and sent by `context-send ask`),
starts or ends a step, links a thread, finds a lead, or marks a behaviour critical; `check` at the
write stage and at the start of the first slice.

**Limits.** The ledger refused 5 of about 430 calls, most for a field that the form required and no
reader read. The new form requires few fields: for a question only the ask, the background and the
choices.

**Tested through.** Its command line on a scratch run folder: each record type, the refusals with
exit 1 and 2, and the output an agent reads.

### The Inbox reader: context-inbox

**What it does.** It reads Plannotator's own log and turns what the owner did in a run's threads
into records. Plannotator already writes everything the owner asked to capture, as append-only JSONL
files under `<home>/.plannotator/inbox/projects/<key>/` (or `PLANNOTATOR_DATA_DIR`). Each line is
`{v, seq, at, kind, id, record}`: a full snapshot of one record, with one `seq` counter across the
whole Inbox. No wrapper around the Inbox tools is needed, and none is written.

The reader:

1. finds the Plannotator project whose `project.json` names the root of the primary checkout, found as
   the run folder is found (`core.worktree` of the shared git folder, else the folder that holds the
   shared `.git` folder, else the top of the checkout);
2. reads every line of its `messages.jsonl`, `questions.jsonl` and `annotations.jsonl`, and keeps
   the lines of threads that the run linked with an `event` of kind `thread`;
   it appends each kept line, raw and unchanged, to the run's `inbox/<thread id>.jsonl` (the raw
   thread, kept for a later Analyse and Learn skill; a question line goes to the thread of its message),
   also when the line yields no record, and also a line that the format check then stops on;
3. checks each line: `v` must be 1, the kind must be known, and each field the reader relies on must
   be there. Fields it does not know are ignored, as Plannotator promises in its source;
4. takes the lines with a `seq` above the cursor, in one `seq` order across every project that names the
   root, and gives each Plannotator record and target one key that it checks against the sources of the
   log, so that a change of state becomes one record:

| Plannotator change | Record |
| --- | --- |
| A question of a linked thread whose first line matches an open question of the run, when no `status` `sent` with that card id names the question yet | `status` `sent`, with `<message id>/<key>` in `ref` (`context-send ask` writes one for every round it sends, so the reader writes no second one) |
| An answer sent on such a question (`sent_reply_id` set) | `answer`, by `owner`, with the note as `why` and `quote`; source `inbox` |
| An answer sent on a card whose question the run settled already (in the chat, or by a drop or a replace) | `interaction` `late-answer` that names the question; and, when its pick differs from the answer that settled it, a `status` fault that names both |
| An answer sent on a card of the phase-end batch | `confirm` on its proposal (change 4) |
| A reaction settled and delivered (`ack.settled_seq` set, `not_sent` unset) | `interaction` `reaction`, with the message that holds it in `of` |
| A comment on message text, sent and not removed | `interaction` `comment`, with the selected words in `words` |
| A comment on a file of an attachment or a guided review, sent and not removed | `interaction` `annotation` |
| A review verdict on a reply, or a verdict on an attachment | `interaction` `verdict`, once for each target |
| An attachment on a message, from the agent or the owner | `artifact` `attachment`, from its structured fields: path, name, kind (in `subkind`), size, media type, sent hash |
| A new message of a linked thread | its subject and body go to `context-artifacts scan --no-stamp`, with the source `inbox:<message id>` and the author `owner` for a person, `agent` otherwise; the `artifact` records that the extractor writes are its own (see [The artifact extractor](#the-artifact-extractor-context-artifacts)) |

5. writes the new cursor.

A pick that the owner saved and did not send is a draft, not an answer, and gets no `answer`
record; the card's `status` `sent` is still written when it matches an open question, unless a `status` `sent` with that card id already names the question, as one that `context-send ask` wrote does. A skipped
question stays open.

**How a card is matched.** Plannotator keys each question by its kind and its first line, with case,
emphasis marks, spacing and closing punctuation set aside. The reader compares that normalized first
line of each question in a linked thread with the first line that the card print wrote for every
question of the run, open or settled, and for each proposal of the run, and takes
Plannotator's `key` from the match. So the agent never pastes a message id or a key into a command.
`context-record add question` refuses a second open question of a run with the same normalized first
line, and the match prefers the open question, so a match is never ambiguous.

A card answered after its question was settled (the owner answered it in the chat, or the agent
dropped or replaced it) is a late answer: the reader records it as an `interaction` of kind
`late-answer` that names the question. When its pick differs from the answer that settled the
question, or the question has no answer, the reader also writes a `status` fault with `part: inbox`
that names both, and exits 1, so the owner is told. Only an answered card that matches no question
and no proposal of the run at all is the fault of a card that matches nothing. After either
fault the cursor moves past the faulting line, so each fault is recorded once, also when Plannotator
writes a later line of the same card.

**A malformed line.** A line that ends with a line break and is not JSON, or has no whole-number
`seq`, is skipped. The reader writes one `status` fault with `part: inbox` that names the file and the
sha256 of the line, lists both on standard error, reads on, and exits 1; the same line gets no second
fault. A last line with no line break may still be written, so it is skipped with no fault and read
once it is whole.

**A changed format.** A line with another `v`, a kind the reader does not know in a file it reads,
or a known record without a field the reader relies on is a format break. The reader then writes no
record, keeps the cursor, and exits 1 with the `seq`, the kind and the field. It never guesses.

**A read cut short.** The reader keeps one key for each Plannotator record and target (a reaction, a
card's status, answer, late answer or fault, a verdict on the review or on one attachment, an
attachment, a malformed line) and checks it against the sources of the log. So a later line of the
same record writes nothing twice, and a read that a hook stops at its time limit writes no record
twice when the next read goes over the same lines.

**A deleted thread.** Plannotator rewrites its files without the lines of a deleted thread. When a
file is smaller than at the last read, or `seq.json` is below the cursor, the reader reads from the
start again and writes no record whose key the log already holds.

**No Inbox.** With no Plannotator data folder, the reader writes once per run a `status` with
`part: inbox` and `state: off`, prints the line `cursor <seq>` (the `seq` of `inbox-cursor.json`, or 0)
after it, and exits 0. With the switch `global.plannotator` off, the run links
no thread, so the reader finds nothing to read.

**Side effects.** None. Reading the files settles nothing in Plannotator: no "Sent" mark is cleared
and no wake is lost, which a read of `read_thread` as a session would do.

**Reads and writes.** Reads Plannotator's files and the run's log and cursor; appends records, appends
each new raw line of a linked thread to `inbox/<thread id>.jsonl`, and rewrites `inbox-cursor.json`.

**When it runs.** From the capture hooks on each prompt and at the end of each turn, and whenever
the agent calls it (in agy, after each Inbox reply).

**Limits.** The files are documented only in Plannotator's source comments, not as an interface;
the engine changed once already (to SQLite and back). The owner asked Plannotator for a documented
feed, `plannotator inbox export --since <seq>`, that would replace this reader. The anchor of a
comment on message text sits inside an opaque annotation object. A thread that no run linked, such as
a general thread, is not captured.

**Tested through.** Its command line against fixture copies of Plannotator's JSONL (field names only,
made-up text), with a line of `v` 2 and a deleted thread; plus the real Inbox in a scratch data folder
where Plannotator is installed.

### The capture hooks: context-capture

**What it does.** It is the entry of the plugin's hooks in Claude Code. The hook config calls it with
the name of the event, and it reads the hook's JSON on standard input.

| Event | Hook | Mode | `timeout` | What it does |
| --- | --- | --- | --- | --- |
| `prompt` | `UserPromptSubmit` | Waits, about a second at most | 5 s | Finds the run of the session. Skips a prompt that the harness made (it starts with `<task-notification>`). Runs the Inbox reader. Runs the artifact extractor on the owner's text, with no stamp. Adds one line of context naming what it recorded, or the reader's fault. |
| `propose` | `UserPromptSubmit` | `async`: the session does not wait | default | Hands the owner's text to the proposer, with the session as its source. An Inbox reply arrives as a prompt that starts with `Plannotator Inbox:`; the hook takes the owner's words from it, and the message id as the source. Then runs the stamp of the pull requests and issues that wait. |
| `stop` | `Stop` | Waits | 10 s | Runs the Inbox reader, so a reaction or a comment that started no turn is recorded at the end of the next turn, and the stamp of the pull requests and issues that wait. |
| `end` | `SessionEnd` | Waits, within 1.5 seconds | 2 s | Runs only the Inbox reader, the cheapest read, and stops early at its budget. |
| `compact` | `PreCompact` | Waits | 10 s | Runs the Inbox reader, so nothing waits unread across a compaction, and adds one line that names the resume print for the session after it. |

Each `timeout` stands in the hook entry of `.claude-plugin/hooks.json`. Each event keeps its own
budget below its timeout and starts no new call past it, so the harness never stops it in the middle
of an append: records are appended whole or not at all, and a read cut short goes on at the next
event. A stamp of a pull request or issue never runs in a waiting `prompt` hook.

No event matcher tells the owner's text from a prompt that the harness or a plugin made, so the
script tells them apart itself.

**What it never does.** It never runs text. Message text goes to a subprocess on standard input,
with the argument list fixed in code and no shell. It exits 0 on every fault: a hook that exits 2
blocks the prompt. A fault it can write down becomes one `status` record with `part: capture` and
`state: fault`. With no run whose newest event names the session, it writes nothing.

**Reads and writes.** The hook input; the run's log, through the reader, the extractor and the
proposer.

**When it runs.** On each owner prompt, at the end of each turn, before a compaction and at the end of the session.

**Limits.** The hooks prototype tested the prompt, the turn end, the sub-agent end and the session
end in headless runs. Not tested live: the hook on an Inbox wake (shown only by 13 earlier transcript
records), the 1.5-second budget of `SessionEnd` in an interactive session, and compaction started by
the harness. A "Send now" reply that lands in a running turn, and any reply in a `claude -p` run, fire
no prompt hook; the turn-end reader still records its answers, and the proposer misses its words. A
hook adds about 2 seconds when it waits on a model, so the model call runs only in the `async` hook.
agy has no tested hook path: in agy the context system runs only by skill text.

`hooks/compaction.py` stays a separate hook. It used to find its run by the run file of the old ledger; change 6
rewired it to find the run by the log.

**Tested through.** Each hook script fed the stdin JSON fixtures recorded in the hooks prototype,
including message text with shell characters; plus one live headless trial at verify.

### The proposer and the transcript net: context-propose

**What it does.** Two passes with a small model find the records that no one wrote.

- **Owner messages.** For each owner message, the model answers one question: does it hold a want,
  a like, a correction, a decision or a fact that reaches past this one task? It gets the open
  questions of the run with the message, and a candidate that answers an open question is dropped:
  the agent records that answer, with its why. Each other candidate becomes a `proposal`, with the
  owner's words as the quote, a one-sentence summary and a few tag nouns. A type the model cannot
  tell is `unsure`.
- **The transcript net.** At the end of a phase, the model reads the stretch of the session since the
  phase's `started` event, with the transcripts of the session's sub-agents, and lists the choices
  that the agent made. It runs twice, and the union counts, because one pass missed up to two of five
  choices. It gets a list of the rules that dictate choices (model tiers, the commit flow), and drops
  what they dictate. Code decides whether a choice is recorded, through the search: a candidate
  whose ask equals that of a `decision` or a `question` of the run is dropped, and so is one that the
  search, with the rerank, picks among the `decision` and `question` records of the run. The rerank
  is the match, so it needs the model, and a model that is off leaves the candidate. Each other one
  becomes a `proposal` of type `decision`, by `model`.

What happens to a proposal depends on `global.capture.proposals`:

| Value | Effect |
| --- | --- |
| `confirm` (the default) | The proposal waits for the phase-end batch. |
| `direct` | The command writes the record itself, of the proposed type, by `model`; it counts at once. A candidate of type `unsure` has no type to write, so it stays a proposal and waits for the batch. |
| `off` | The command writes nothing. The hook does not call it. |

With no model command (in agy, or with `claude` missing), the command writes once per run a `status`
with `part: proposer` and `state: off`, and exits 0.

**Reads and writes.** The owner's text on standard input, or the transcript files of the session; the
log; appends `proposal` records, or records by `model` in `direct` mode.

**When it runs.** The owner-message pass from the `async` prompt hook. The net from skill text, at the
end of each phase, before the batch.

**Limits.** On 60 owner messages, the model told lasting content from a one-off order in 59. Its type
was right as the first record in 77% of messages, and as the only record in 20%: the type is a
default the owner may change. It wrote 4.7 candidates per general message, so a phase with many owner
messages makes a long batch. The sample had no like and no message that hides one lasting sentence
in a long order. The net found 72% to 83% of the agent's real choices per pass and 83% for the union
of two passes; which ones it missed changed between passes, and 22% to 27% of what it listed was
dictated or routine. It cannot tell whether a choice is recorded. In agy the proposer is off, so a
like or a correction said there is never proposed.

**Tested through.** Its command line with a stub model command named by `CONTEXT_MODEL`. The quality of
the model is an evaluation on the labelled set of the prototype, run by hand, not a test.

### The artifact extractor: context-artifacts

**What it does.** It finds the artifacts that a text names, with no model, and records each mention by
its place: attachments (from the Inbox reader), URLs, paths, commits, pull requests and issues,
claude.ai artifact links, and Inbox message and session ids. It normalizes each location: a pull
request or issue as `owner/repo#N`, a commit as `owner/repo` and the full hash (a commit link keeps
its hash as written, so a short one stays short), a path relative to the
repo, a claude.ai link without its query, an Inbox message id as `inbox:<id>` and a session id as
`session:<id>` (kind `other`, with the subkind `inbox_message_ref` or `session_id`). A commit or a `PR #N` in a checkout with no GitHub remote
is still recorded, with no `repo` key and no stamp. It stamps what is known at the time of the
mention, with no content: whether the path exists, its time of change, whether it is a folder; the
state of a pull request or issue.

The state of a pull request or issue comes from `gh`, which can be slow, so it never runs in a
waiting hook. In the waiting `prompt` hook, and for each message body that the Inbox reader hands
over, the extractor records the mention with `state: pending`. The stamp runs later, in the `async`
hook or at `stop`: one `gh` call per pull request or issue (a second, `issue view`, when `pr view`
fails), with a time limit of 5 seconds each, and
one later `artifact` record of the same place that names the pending one and holds the state; past
the limit, or when `gh` fails or is missing, the state is `unknown`. A scan that the agent runs
itself, such as the phase-end `transcript`, stamps at once under the same limit.

Its rules against false hits come from the prototype:

- A hash counts only when `git cat-file` finds the commit.
- A bare file name counts only when `git ls-files` has a file of that name; with several, it is
  marked `ambiguous` with its candidates.
- URLs are masked before the other matchers run.
- A path with a placeholder sign (`<`, `>`, `*`, `{`, `}`, `$`, `|`, `...`), a date or fraction shape,
  or a stem that ends in `_` or `-` does not count. A path needs a known top folder, a known
  extension or an absolute root.
- `owner/repo#123`, `localhost` and `example.` are kept, marked `maybe_example`.
- A mention inside a fenced code block is marked `in_fence`. Inline code is not a sign of an example:
  agents put nearly every real path in backticks.
- In tool output of a transcript, only commits, pull requests, issues and artifact links count; paths
  there are file listings.
- A pull request and an issue share one number space, so both are kind `pr_or_issue`; a reader
  resolves which at read time.

A message names one location once: the extractor writes one record per location and source, and the
prints group the mentions of a location.

**Reads and writes.** The text on standard input, or the transcript files of a session; the repo, by
`git`; GitHub, by `gh` (the command named by `CONTEXT_GH`, a stub in tests); appends `artifact`
records.

**When it runs.** On each owner prompt from the hook; on each Inbox message body from the reader; on
the session's transcript and its sub-agents' transcripts at the end of a phase, with the net; the
stamp from the `async` hook and at `stop`.

**Limits.** Paths reach about 90% precision (the loss is bare file names that match many files) and
about 95% recall after the bare-name rule. A thread named by its title, "the PR above" or "the last
commit" is not findable without a model. The commit and bare-name rules need the repo at the time of
capture. A third of the paths and two fifths of the attachments that messages named were already gone
when the prototype read them, so the existence stamp is taken at capture, never later. A bare `#45`
with no `PR` word is skipped on purpose.

**Tested through.** Its command line on fixture Inbox lines, a fixture transcript and a scratch git
repo; a stub `gh` named by `CONTEXT_GH` stands in for GitHub, and no test reaches the real `gh`.

### The search: context-search

**What it does.** It finds earlier records that may say the same thing as a new text: the second time
the owner gives a rule, a like or a correction in other words, in this run or another run of the
project. It ranks by keywords (BM25, about 60 lines of own code, with light stemming) over the words of
each record: the quote, the summary, the tags and the text fields that the type file marks. With
`--rerank`, one model call reads the top 20 and picks up to five matches.

Its results are suggestions, "may repeat", for the owner to confirm. Nothing is enforced on a match.

**Reads and writes.** The logs of the run or of every run of the project; writes nothing.

**When it runs.** When the agent asks (before a question, to see whether it was settled before); from
the batch print, for the "may repeat" line of each proposal; from the net, to find a choice that is
already recorded.

**Limits.** Keywords put an earlier occurrence in the top five for 9 of 17 groups, with a precision of
about 0.19. The rerank lifts the precision to about 0.6 and the groups found to 10 of 17. Three groups
whose statements shared no words (record everything, an optional switch, one batch of questions) were
missed by every method. A summary alone can drop the word that matters, so the original words stay in
the index.

**Tested through.** Its command line on a fixture corpus with known repeat groups, with the stub model
for the rerank.

### The prints: context-print

**What it does.** It prints the views that readers need, by replaying the log. A print never writes to
the log.

| Print | Holds | Reader |
| --- | --- | --- |
| `resume` | The idea; the last event, with its note; the line `Stage: <name> (<slice>)` from the newest `stage` record, with the slice only when the record holds one, and no such line for a run with no `stage` record; the autonomy; the linked threads; the open questions, with where each was sent; the decisions that wait for a second look; the decisions with their why; the proposals that wait; the leads that Verify noted; what the Inbox brought after the run's newest event (the answers, with their question, the interactions by kind, and the statuses by their state, a fault with its why), the last Inbox `seq` read, or the line `The Inbox was not read.` when the run has no `inbox-cursor.json` | A session that starts or resumes a step |
| `decisions` | `decisions.md`, in the sections of today: Least confident, Changed in the build, Product design, Architecture design, Program design, Slices and tests, with the block `### Critical behaviours` at the end of Product design; with the table columns Decision, Decided and By, and a `**Kept:**` line on a decision that a status `kept` names | The write stage, the plan gate, the writer briefs, Verify's decisions check and Ship's final review |
| `cards` | One Inbox message body with the round of the open questions not yet sent (the section of each explained question above its block, then the heading `Quick questions` before the quick ones), in the form of the `idea-to-code:inbox` skill; or the lettered chat form with `--chat` | The session, to ask |
| `batch` | One card per waiting proposal of the phase, for the phase-end batch | The owner |
| `autonomy` | The autonomy of the run and where it came from: the run's newest `autonomy` event, then the workspace `i2c.yaml` (when it holds the block `workspace`), then the repo `i2c.yaml` (whatever blocks it holds), then `step` | Every step that decides whether to stop for the owner |

The `decisions` print keeps today's headings and columns, because Build, Verify and Ship read them.
Least confident lists each decision of the agent that holds a doubt, and also each question whose newest
answer is by the agent and holds a doubt. It says `The agent made no decision of its own.` when no decision
of the agent stands (a delegated answer is no decision of the agent). It refuses, as today, when the run
holds decisions of the agent and none of them holds a doubt. It is
printed when asked, and no longer again by every write; `context-record check --change` finds a
`decisions.md` that is not equal to its print.

The card prints write the first line of each card from the record, so that the reader can match the
card later. A batch card reads "Keep this as a <type>: <summary>?" with the owner's quote as its
background and a "May repeat" line when the search finds an earlier record. Its choices are: keep as
it is; keep, and make it a rule; keep, and make it a check; keep, and make it a decision record; keep,
and make it a glossary term; drop. The owner may answer with another type in their own words.

Every print checks its output for a home path before it writes, as Privacy says.

**Reads and writes.** The log of the run, or of every run of the project for the
`May repeat` line of `batch`; `i2c.yaml` files
for `autonomy`. Writes only to standard output, or to the file of `--out`.

**When it runs.** `resume` at the start of each step; `cards` for the chat form of a question round (a round that goes to the Inbox is built by `context-send ask` from the module `context_cards`, which runs no `context-print cards`); `batch` at the
end of each phase; `decisions` at the write stage and after a change of a decision in Build.

**Tested through.** Its command line on fixture logs, compared with expected files: decisions,
resume, batch cards; each print checked for no home path and no message text beyond the owner quotes
it is meant to show.

### The sender: context-send

**What it does.** It builds, sends and records each message of a run to its owner, so that the
session types no question block, no diagram and no checklist. It has four words.

- `ask` takes a round of questions as a JSON list, writes one `question` record for each item,
  sends every open question that has no `status` `sent` as one Inbox message to the thread of the
  run (one block each, as `context-print cards` forms them, under the idempotency key that
  `context-print cards` gives for the same questions), and writes a `status` `sent` for each
  question that went. A second call posts nothing new, and a failed send leaves the round to send
  again.
- `stage <name>` writes a `stage` record in the phase of the newest `started` event and, at the
  four design levels of the Idea phase, Intake of the build, Mechanical checks of verify and Final
  review of Ship, sends a stage opener: a diagram of the stages of the phase with the current one
  marked (the opener of a build draws the slice diagram in place of the stages, with the finished slices marked and no slice current); at Architecture design, Program design and Slices and tests it also lists what the level before settled. An opener stops nothing.
- `say` sends the text of a file, unchanged, as one message. It writes no record but the status `withdrawn` of each card that it named. `--done
  <message id>/<key>` and `--supersedes <message id>/<key>`, each as often as needed, reach
  Plannotator as the lists `done` and `supersedes` of the message.
  `context-record add status --state withdrawn` is refused on a question that is still open: a withdrawal settles no question.
- `slice S<n>` sends the summary of a finished slice of a build from the file `slices/S<n>.md`, with the slice diagram and the progress line. It refuses a slice with an open box, a missing file and a summary that breaks a limit, and writes no record but the `status` `withdrawn` of a card that it named.

A message that it sends carries the checklist of the thread, built from the log and from the
change folder at the send; when Plannotator refuses a message that carries the list with a
`validation_error`, or with an `invalid_arguments` whose message holds `steps:` (a list past twelve
steps), the message goes again with no checklist, and when Plannotator takes that send
it counts as sent (one line on standard error says that the checklist was refused); when that send
is refused too, the send has failed (a message that carries `supersedes` goes on when that second refusal is
`invalid_supersedes`), and a refusal with another code is not sent again. A message
that carries `supersedes` refs and that Plannotator refuses with `invalid_supersedes` (the
person ticked a card that it withdraws and did not send it) goes again with no `supersedes`, after
the fallback of the list (a third call when the list fallback fired first); one line on standard error
names the refs not withdrawn, and the message counts as sent; when that send is refused too, the
error of the last call is on standard error and the send has failed. When Plannotator took the send with no
`supersedes`, the command writes a `status` `withdrawn` with `refused: <card>` for each card that it named itself, so that no later message names the card again. At a stage that has no
opener it replaces the checklist with the action `steps` of Plannotator and sends no message. A
list past twelve steps, the limit of Plannotator, is folded in five ways only (the parts of the run that ended into one step, the parts to come into one step, `Verify` and
`Ship` into one step, each run of two or more done slices in a row, the open slices furthest ahead),
around the slice in work and the open slice right after it, and never into one step `Build`; a
list that still passes twelve is sent, refused, and the message goes out with no checklist. The command sends through the script command of
Plannotator (`plannotator inbox call --session <value of CLAUDE_CODE_SESSION_ID> send_message -`, the message as JSON on standard input;
`CONTEXT_PLANNOTATOR` names another program in a test). With `global.plannotator` off, with
`--print` or in a shell that names no session, it sends nothing and prints the message. Three
sends stay with the session: the first message of a thread and every send of the debt skill, with its
harness tool, and the review of a gate, which the session sends from its files with
`plannotator inbox call`, and with its harness tool where the shell names no session.

**Reads and writes.** The log of the run and the change folder `openspec/changes/<run name>/`
(`design.md` and `tasks.md`) for the checklist; `i2c.yaml` for the switch. It writes `question`,
`status` and `stage` records and sends over the process of Plannotator.

**Tested through.** Its command line against a stub program in `CONTEXT_PLANNOTATOR`, on scratch
run folders and change folders.

### The outputs: context-output

**What it does.** It turns the owner's answers of a phase-end batch into drafts. For each confirm that
names an output and has no draft yet, it writes a draft of a rule, a check, a decision record or a
glossary term into the run folder's `captures/`, in the form that the domain-modeling skill uses there
(a `Target:` line and the text). The write stage of the Idea phase already moves the captures into the
repo, so a draft reaches the repo only through a reviewed change. Each draft gets a `status`
`drafted` on its confirm.

**Reads and writes.** The log; writes files in `captures/` and appends `status` records.

**When it runs.** After the owner's answers of the batch are in the log.

**Limits.** The drafts are text for the owner and the write stage to finish. Delivering a rule at the
moment it applies (by path, by role, by phase) is part of the ideal design, not of this system; the
rule-delivery prototype could not show that delivery at the edit beats a rule in the guide, and found
that agents edit through the shell, past an edit hook.

**Tested through.** Its command line, which applies the owner's answers of a phase-end batch to
confirmed records and writes the drafts into the run folder.

### The compaction hook

**What it does.** `hooks/compaction.py` saves the summary of a compaction in the run folder and tells
the session after it what to read again. It stays a separate hook beside the capture hooks. It used to
find its run by the run file of the old ledger; change 6 rewired it to find the run whose log holds the newest `event`
that names the session, and its text after a compaction names `context-print resume`.

**When it runs.** On `PreCompact`, `PostCompact` and a `SessionStart` after a compaction, as today.

**Tested through.** The hook script fed a fixture of a compaction event on standard input, over a
scratch home whose run folders hold a log, finding its run by the log.

### The converter: context-convert

**What it does.** It turns the old ledger of a run at work into a log, once, when that run resumes on the released plugin:

| Old | New |
| --- | --- |
| `idea`, `idea_history` | A `want` with `idea: true`, and one later `want` per older wording |
| An entry of kind `question`, open | A `question` |
| An entry of kind `question`, settled | A `question` and an `answer` |
| An entry of kind `choice` | A `decision` |
| `asked_in` of an entry | A `status` `sent` |
| `replaces` of an entry | `replaces` of the new question or decision |
| A dropped entry | A `status` `dropped` |
| `kept` of an entry | A `status` `kept` per keep |
| A claim | A `claim` |
| A critical mark, and its drop | A `critical`, and a `status` `dropped` |
| An event of `run.yaml` | An `event` |
| `autonomy` of `run.yaml` | An `event` of kind `autonomy` |

Each record keeps the old id in its `source.ref` (`questions.yaml#` and the id), and the time of the
old record in `at`, through the `at` of the core's append. An event of the old steps `explore` and
`propose` becomes an event of the step `idea`; an event of any other step that the `event` type does
not list is refused with the list of the steps found, and nothing is written for that run. The
converter keeps every entry of an old ledger: it writes a record for each, or refuses the run and
writes nothing; it never drops one in silence. The old files stay where they are, untouched, as a frozen record. The Inbox saves
(`inbox/<thread>.json`) are not converted: no reader ever opened them. Archived ledgers are not
converted.

**Reads and writes.** `questions.yaml` (of the run folder or of the change folder) and `run.yaml`;
writes `log.jsonl`.

**When it runs.** Once per run at work, when the run resumes on the released plugin. Change 6 converts no run at work (q111).

**Tested through.** Its command line on copies of old ledgers, with made-up text, and in a live trial
in a scratch repo at the reconcile pass.

### The config key: global.capture.proposals

`global.capture.proposals` in `i2c.yaml` takes `confirm` (the default), `direct` or `off`, as the
proposer says. The workspace file wins over the repo file, as for `global.autonomy`. `check_config.py`
refuses any other value and any other key under `global.capture`.

The key needs a new config version: the next free one at the reconcile pass, 6 or later, because the
workspace change takes version 4 and the Build change takes 5. Change 4 makes the proposer and the
hooks read the key; the reconcile pass adds it to `check_config.py`, its docs and `examples/i2c.yaml`
with its version number, because the repo raises the version with each key the check script accepts,
with a step of `migrate_config.py`, a section of `MIGRATE.md` and a
record under `maintainer/fixtures/setup-version/`.

The switch `global.plannotator` stays. The log does not depend on Plannotator: with the switch off,
the agent records each answer typed in the chat, and only reactions and annotations are missing. A
Board card tracks the owner's wish to remove the switch later.

**Tested through.** The command line of `check_config.py` on fixture `i2c.yaml` files, as the config
tests do today.

### The skill text

The skill `idea-to-code:context` (`skills/context/SKILL.md`) is the one home of the rules for agents.
It says:

- Ask a round with one call, `context-send ask`, which writes each question (a card included), sends the round and records it (or show the lettered text of `context-print cards --chat`).
- Start a stage with `context-send stage "<stage name>"`, which writes the `stage` record and, at a stage that has an opener, sends it. A `stage` record is no `event`.
- Write a `decision` for every choice between options that a later session or a reviewer could need,
  in every phase, when it is made, with its reason and, for a choice of the agent, its doubt.
- Record each owner answer typed in the chat with `context-record answer`, by `owner`, with the why
  and the quote in the owner's words.
- Record a want, a like or a correction that the owner says plainly, by `owner`, with the quote. The
  proposer is the net for what the agent misses, not the first way.
- In Verify, write one `lead` note for each lead that a pass put in the debt log, with the id of its debt entry (`--debt`).
- Start a step with `context-print resume` and an `event` `started`; end it with the net, the batch
  and an `event` `ended`; stop with an `event` `stopped` and its note.
- Link the run's thread with an `event` of kind `thread` on the first Inbox send of a run.
- Run `context-inbox read` before acting on an Inbox reply. With the hooks it has already run, and it
  finds nothing new.

Change 6 moved every skill from the old ledger to these commands. The rules moved into this one skill, so
the three prose files that restated the ledger (8,098 words, all loaded for a grill) shrank to
the skill and the pages it names.

**Tested through.** The tree check refuses a call of the old tool in a skill at every commit, and one live
trial of a whole run ran at the reconcile pass (`openspec/changes/context-reconcile/evidence/trial.md`).

## Interface sheet

Settled at Program design.

Every command is a Python script, `skills/context/<command>.py`, run as `python3
<plugin root>/skills/context/<command>.py`. The skill text and this sheet write the short form
`context-record`. Every command takes `--run <run folder>`, the full path that the lines of `RUN.md`
print.

Every command but `context-capture` ends with one of three exit codes:

| Code | Means |
| --- | --- |
| 0 | Done. |
| 1 | Refused, or a check failed. Standard error says why, one line per cause. The files are unchanged, except for `context-send`, which exits 1 with records written: the questions of a round whose send failed, the `stage` record of a stage with no thread or a failed send, and the statuses of a send whose answer names no card for a question. |
| 2 | A wrong call (an unknown subcommand, type or option, a bad value form) or a missing file or folder. |

### Core library

The commands call it; no skill does.

- `context_core.append(run, type, body, *, by, phase=None, source=None, about=(), at=None) -> record`:
  checks and appends one record, and writes the rest again after a short write; raises `Refused` with the causes. `at` sets the time of the record
  (and the time part of its id) in place of the clock; only the converter passes it.
- `context_core.read(run) -> (records, problems)`: every whole line, and each skipped line with its
  number and cause. Each line is decoded by itself, so a torn line that stops inside a character is one
  skipped line, `not UTF-8`, and the other lines still read.
- `context_core.replay(records) -> State`: the state of the run, by the rules of How a record changes.
  The rule is general: it follows any `about` link, sets on a record only a state that its type file
  lists, keeps a record waiting while its type file names a type it waits for and no record of that
  type names it, and lets a later record of the same type that names an earlier one update it. A new
  type is a new file, with no change of the core, as long as its fields use the field types the core
  knows (`artifact` brought `integer`). See The type files below.
- `context_core.types() -> {name: TypeSpec}`: the loaded type files.
- `context_core.run_of_session(project_runs, session) -> run folder or None`: the run whose newest
  event names the session; when several do, the one whose event has the newest `at`.
- `context_core.model(prompt, text) -> str`: one call of the model command; raises `ModelOff` with no
  command.
- The files: `log.jsonl`, `log.lock` and the envelope of The record. The envelope and the type files
  are a public contract: other tools and old runs read them.
- The environment: `CONTEXT_NOW` sets the time of a write, and a value that is not in the form
  `YYYY-MM-DDTHH:MM:SSZ` is refused; `CONTEXT_MODEL` names the model command.

It hides the lock, the line format, the newline repair after a torn line, the home-folder rewrite, the
id form and the type check.

### Type files: the core library reads them

One YAML file per type in `skills/context/context_core/types/`. The core reads every key below and names no type in its code. Its keys:

- `name`, `version`, `about` (the types its `about` may name, or `any`), `fields` (each with `type`, `required`, `required_from` (the version of the type file from which the field is required), `required_when`, `required_unless`, `allowed`, `label_of`, `names`; the type `answers` also `keys`, `allowed` and `parts`, and a string may hold `one_fenced_block`), `states` (the states a status may set on it).
- `state_field`, `part_field`, `part_states`: the type is a status. It sets the state in `state_field` on the records its `about` names, or notes the state of the part in `part_field`.
- `waits_for`: a record waits until a record of that type names it.
- `replace_field`: the field whose id names an earlier record that this one replaces (`replaces`): a record of any type whose type file holds a `replace_field`, so a question and a decision replace each other.
- `run`: the type holds the events of a run. `run.phase` (`when`, the field values of a record that starts a step, and `field`, the field that names the step) gives the default phase of a new record. `run.session` names the field that holds the session id, for the run of a session.
- `replay`: a list of rules. Each rule has a `rule` (its kind) and names the list (`list`) or the map (`map`) of the replayed state that it fills. A list holds record ids in log order, and a map holds the newest value by record id. The kinds:
  - `open`: the record stays in the list while no record of a type in `until` names it, its newest state is not in `states`, and (with `replaced: true`) no later record replaces it.
  - `lacks`: the record is in the list when the newest record of the type `of` that names it is by `by`, holds the field `field`, differs in it from this record's field `differs_from` (which is set), and leaves the field `lacks` empty.
  - `second_look`: the record is in the list when the record its field `link` names was replaced, and the newest replacement was settled by a record of the type `settled_by` whose label (the first set field of `label`) differs from the newest one on the replaced record (or that one had none); unless its newest state is in `states`, or (with `replaced: true`) a later record of its type replaces it.
  - `chain`: a record that holds the field `field` sets the map at the first record of its chain (the records of its type that name each other) to that value.

  An unknown kind refuses the load: `types()` raises an error that names the file and the kind. The first release holds these rules: `question` keeps `open_questions` (open until an `answer`, `dropped` or replaced) and `needs_why` (the newest answer by owner picks another label than `recommended` with no `why`); `decision` keeps `second_looks` (link `opened_by`, settled by `answer`, label `choice` then `other`, ended by `kept` or a replacement); `critical` keeps `critical` (open until `dropped`); `claim` keeps the map `marks` (field `mark`). `stage` keeps `stages` (an `open` rule with no `until`, `states` or `replaced`: every `stage` record, in log order).
- `State` gives each list and map by its name as an attribute (`state.open_questions`), with every name that a rule of a loaded type file names, empty when no record fills it. It also gives `states` (id to the newest state a status set), `waiting`, `named` (id to the records that name it, by type, in log order) and `replaced_by` (id to the id of the newest record of its type that replaces it).

### Record command: context-record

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
- `--<field> <value>`: one option per body field of the type, by its name in kebab case. A list field
  takes the option again for each item. A boolean field is a flag with no value, such as `--idea`.
  In a group field, each sub-field binds to the group option before it: `--choice "A key in the
  service config" --pro "..." --con "..." --choice "A constant in the code" --pro "..." --con "..."`.
- The envelope options `--run`, `--phase`, `--by`, `--source` and `--about` keep their names. A body
  field of the same name, such as the `source` of a claim, is given in a body file.
- `--body-file`: the body as one JSON object, from a file or from standard input. It suits a long text
  with shell characters, written with a quoted heredoc. Field options and `--body-file` together are
  a wrong call.
- `--phase`: default, the step of the run's newest `started` event, or `none`.
- `--by`: default `agent`. A record by `owner` needs `--quote` or the `quote` field when its type has
  one.
- `--source`: default `chat:<session id>` from `CLAUDE_CODE_SESSION_ID`, else `tool:context-record`.
- `--about`: an id of a record that this one names. `opened_by` and `replaces` add their id to
  `about` by themselves.
- Output: the new id, alone on one line.
- Exit 1: a required field is missing; a value is not allowed; an `about` id names no record of the
  project, or a record of a type the type file does not allow; a status sets a state that the named
  record's type does not list; a `stopped` event has no note; a question has the same normalized first
  line as an open question of the run, unless it replaces that open question; a decision's `pick` or a question's `recommended` is not one of
  its labels.
- Exit 2: an unknown type or field; no run folder; a bad `--source` form; a body file that is missing
  or not a JSON object.

**answer**

- `<question id>`: an open question of the run, or one that needs a why.
- `--choice`: a label of the question, or the letter of the label in the chat form (`a` is the first).
- `--other`: the owner's own words, for an answer that is none of the labels.
- `--by`: required, unless `--delegated` is given. `--rule` is required with `--by rule`, and goes
  with `--by rule` only.
- `--delegated`: the agent answered for the owner under the autonomy rule. The answer is by `agent`
  with `delegated: true`; `--by` may be left out.
- `--quote`: required with `--by owner`.
- `--phase` and `--source`: the defaults of `add`.
- Output: the new id.
- An owner answer that picks another label than the recommended one with no `--why` is written; the
  exit is 0, with one line on standard error saying that the question needs a why.
- Exit 1: the question is settled, dropped or replaced; the label is not one of the question's; both
  or neither of `--choice` and `--other`; `--by owner` with no `--quote`; `--by rule` with no
  `--rule`, or `--rule` with another `--by`; `--delegated` with a `--by` other than `agent`.
- Exit 2: no such id in the run, or an id of a record that is no question; no run folder; a bad
  `--source` form.

**check**

- With no flag: every line parses, every record fits its type, every `about` id resolves to a record
  of the project, no home path. A torn last line that does not parse is reported. Each flag adds its checks to these.
- `--settled`: no open question, no question that needs a why, no second look, no record that waits
  by its type file (a waiting proposal, once change 4 adds its type).
- `--claims`: no claim whose source file changed since its `read_at` commit, by `git diff` run in the
  current folder. A claim that a later claim updates, and a source that is a URL or a command, are
  not compared.
- `--change <change folder>`: five checks, with the design read as the old `lint` read it: the section
  checks run only on a design that holds `## Slices`, and a `Seam:` line is read only in a slice block
  (a `### ` heading under `## Slices`) outside a code fence. No record id in any text file of the change folder,
  `decisions.md` too; the behaviour of each critical mark that holds is the name of a requirement of a
  spec of the change; the sections `Seam map`, `Interface sheet`, `Libraries`, `Docs` and `Slices` of `design.md`
  stand in that order, with none after `Slices`; each name on a `Seam:` line is a row of the seam
  map; `decisions.md` equals its print.
- Output: one line per finding on standard output, with the record id or the file and line.
  Nothing when clean.
- Exit 0 clean; 1 with findings; 2 with no run folder or no change folder.

It hides the type registry, the replay and the rules of each check.

### Inbox reader: context-inbox

```text
context-inbox read --run <run folder> [--data-dir <folder>] [--budget <seconds>]
```

- `--budget`: the time the read may take. Past it, the reader reads no further line, writes the
  cursor for the lines it consumed, and exits as any read does (the exit bullets below): it reads every file
  whole, so a malformed line past the stop counts too; the next read goes on from there. The lines of every
  project that names the root are read in one `seq` order, so a read that the budget stops leaves no
  unread line below the cursor. The hooks pass it.

- `--data-dir`: Plannotator's data folder; default `PLANNOTATOR_DATA_DIR`, else
  `<home>/.plannotator`.
- Order: the run must have linked its thread with an `event` of kind `thread`; a read before that
  writes nothing.
- Writes: records into `log.jsonl`; each raw line of a linked thread into `inbox/<thread id>.jsonl`.
- Output: one line per record written (`<id> <type> <kind or state>`, and the extractor's
  `<id> artifact <kind> <normalized>`), then `cursor <seq>`.
- Exit 0: done, also with nothing new, with no linked thread, and with no Plannotator data folder (it
  then writes the `status` `off` once per run).
- Exit 1: a format break; the line's `seq`, kind and the missing or changed field on standard error;
  no record written and the cursor unchanged. Also exit 1 when an answered card of the linked thread
  matches no question of the run (proposals and leads join the match in changes 4 and 5), or is a late answer whose pick differs from the
  settled answer: the records before it are written, one `status` fault names the card (and the
  settled answer), the card is listed on standard error, and the cursor moves past its line.
  Also exit 1 when the core refuses a record: the records before it stay and the cursor file is not
  written.
- Each new message body of a linked thread goes to the artifact extractor with no stamp: a pull
  request or issue is recorded with `state: pending`, and the stamp runs later. The reader runs
  `context-artifacts scan --no-stamp` once for each new message, with the source `inbox:<message id>`;
  the extractor keeps one record for each location and source, so a later snapshot of the message or a
  read from the start writes nothing twice. A failed scan does not fail the read: it writes one `status`
  `fault` with `part: inbox` and the message id in `ref`, once for each message, and the lines the scan printed are printed beside it. A kept message whose line is gone from the run
  folder's `inbox/` writes one such fault too, once for each message: a read that starts again from the same
  cursor writes no second one. With `--budget`, a scan
  starts only while the budget is not spent; the messages not handed over are kept in
  `inbox-cursor.json`, and the next read hands them over first, from the run folder's
  `inbox/<thread id>.jsonl`.
- Exit 1 also for a malformed line: a line that ends with a line break and is not JSON or has no
  whole-number `seq`. One `status` fault with `part: inbox` names the file and the sha256 of the line,
  the line is skipped and the read goes on; the same line gets no second fault. A last line with no
  line break is skipped with no fault.
- Project: the root of the primary checkout, found as the run folder is found (`RUN.md` of the
  `idea-to-code:grilling` skill).
- Dedupe: one key per Plannotator record and target, checked against the sources of the log, so that
  a later line of the same record writes nothing twice.
- Exit 2: no run folder; a `--data-dir` that does not exist.

It hides Plannotator's file layout and line form, the project key, the cursor, the one key of each
record, the card match, the recovery after a deleted thread and the dedupe.

### Capture hooks: context-capture

```text
context-capture prompt | propose | stop | compact | end
```

- Input: the hook's JSON on standard input (`session_id`, `prompt`, `transcript_path` and the other
  fields of the event).
- Registered in the plugin's hook config: `UserPromptSubmit` calls `prompt` (`timeout` 5) and, with
  `async: true`, `propose`; `Stop` calls `stop` (`timeout` 10); `PreCompact` calls `compact`
  (`timeout` 10); `SessionEnd` calls `end` (`timeout` 2).
- Output: for `prompt`, a `hookSpecificOutput` with one `additionalContext` line when it recorded
  something, the reader stopped on a format break, or the reader wrote a card fault; for `compact`,
  one line on standard output that names the resume print; otherwise nothing.
- Calls, each reader call and each stamp with `--budget` below the hook's timeout: `prompt` runs `context-inbox read`
  and `context-artifacts scan --no-stamp`; `propose` runs
  `context-propose message` and then `context-artifacts stamp`; `stop` runs `context-inbox read` and
  `context-artifacts stamp`; `compact` and `end` run `context-inbox read`.
- Exit: always 0. A hook that exits 2 would block the prompt.
- It reads `global.capture.proposals` and skips `propose` when it is `off`.

It hides the filter of harness prompts, the parse of an Inbox wake, the run of the session, the time
budget, and the calls of the reader, the extractor and the proposer.

### Proposer and transcript net: context-propose

```text
context-propose message --run <run folder> --source <kind>:<ref>
context-propose transcript --run <run folder> [--session <id>] [--since <time>]
                           [--passes <n>] [--rules <file>]
```

- `message`: the owner's text on standard input.
- `transcript`: `--session` defaults to `CLAUDE_CODE_SESSION_ID`; `--since` defaults to the time of the
  phase's newest `started` event; `--passes` defaults to 2; `--rules` names a file of the rules that
  dictate choices, one per line.
- Environment: `CONTEXT_MODEL`, the model command (a stub in tests).
- Output: one line per record written (`<id> proposal <type>`, or `<id> <type>` in `direct` mode);
  `off` alone when the key is `off` or no model command exists.
- Exit 0: done, also when off. Exit 1: the model's reply is not the JSON the prompt asks for, or the
  model command failed; nothing written. Exit 2: no run folder; no transcript for the session; no text
  on standard input; a bad `--source`; for `transcript`, a `--passes` below 1, a `--rules` file that cannot
  be read, a `--since` that is no time.

It hides the prompts, the model's reply form, the union of passes, the drop of dictated and recorded
choices, and the effect of the config key.

### Artifact extractor: context-artifacts

```text
context-artifacts scan --run <run folder> --source <kind>:<ref> --author owner|agent|tool
                       [--repo <folder>] [--no-stamp]
context-artifacts transcript --run <run folder> [--session <id>] [--since <time>] [--repo <folder>]
context-artifacts stamp --run <run folder> [--budget <seconds>]
```

- `scan`: the text on standard input.
- `--no-stamp`: run no `gh`; record each pull request or issue with `state: pending`. The `prompt`
  hook and the Inbox reader pass it.
- `stamp`: for each pull request or issue of the run whose newest record holds `state: pending`, one
  `gh` call (two when `pr view` fails and `issue view` follows) with a time limit of 5 seconds each, and one later `artifact` record that names the pending
  one, with the state, or `unknown` past the limit or on a failure. `--budget` is a number of seconds for the
  whole stamp: a place the budget cuts stays `pending`.
- `transcript`: the session's transcript and its sub-agents' transcripts, found by the session id in
  Claude Code's project folder; the source of each record is `transcript:<session id>#<line>`, or
  `transcript:<session id>/<sub-agent id>#<line>` for a sub-agent's line. It stamps at once.
- `--repo`: the checkout to resolve commits and bare file names in; default the current folder's
  checkout.
- Environment: `CONTEXT_GH`, the `gh` command (a stub in tests). With no `gh`, a pull request or issue
  is recorded with the state `unknown`. With no GitHub remote, a commit or a pull request with no
  repo is recorded with no `repo` key and no stamp.
- Output: one line per record written (`<id> artifact <kind> <normalized>`).
- `transcript` credits `owner` only with a user line of the session's own file, `agent` with a user line
  of a sub-agent's file, and records no harness line (`isMeta`, `isCompactSummary`, an `origin` kind other
  than `human`, a `<task-notification>` text). It looks under the `projects` folder of `CLAUDE_CONFIG_DIR`,
  else of `<home>/.claude`.
- Exit 0: done. It never refuses a text. Exit 1: the core refused a record. Exit 2: no run folder; no repo at `--repo`; a `--source` that is
  not `<kind>:<ref>` with a source kind of the core; no transcript for the session; a `--since` that is
  not a time.

It hides the matchers, the false-hit rules, the normalization and the stamps.

### Search: context-search

```text
context-search find --run <run folder> [--all] [--type <type>]... [--limit <n>] [--rerank]
                    [<text>]
```

- `<text>`: the text to match; from standard input when left out.
- `--all`: every run of the project, not only this run.
- `--limit`: default 5.
- `--rerank`: one model call picks the matches among the top 20 keyword hits.
- Output: one line per hit, best first: `<id> <run> <type> <score> <summary or first words>`. With
  `--rerank`, only the model's picks, marked `may repeat`.
- Exit 0: done, with or without hits; a rerank whose model is off, fails or answers in no form that is
  asked for falls back to keywords and says so in one line on standard error. Exit 2: a wrong call:
  no run folder, an unknown option, a `--limit` that is not a whole number of at least 1, or no text.

It hides the index, the stemming, the ranking and the rerank prompt.

### Prints: context-print

```text
context-print resume    --run <run folder>
context-print decisions --run <run folder> [--out <file>]
context-print cards     --run <run folder> [--chat]
context-print batch     --run <run folder> [--phase <phase>] [--chat]
context-print autonomy  --run <run folder> [--repo <folder>]
```

- `--out`: write the print to the file in place of standard output.
- `--chat`: the lettered chat form, for the switch `global.plannotator` off.
- `cards` and `batch`, Inbox form: standard output holds the message body; standard error holds one
  line `idempotency_key: <key>`, to pass to the send, so a repeated send is one message.
- `autonomy`: prints `<value> (<source>)`, where the source is `run`, `workspace`, `repo` or
  `default`. `--repo` names the repo folder; with none, it is the current folder. The workspace file
  is the `i2c.yaml` in the folder above the repo's primary checkout, and counts only when it holds the
  block `workspace`; the repo file counts whatever blocks it holds.
- Exit 0: done; `cards` and `batch` print nothing when nothing waits. Exit 1: the
  print would hold a home path; `decisions` with agent decisions and no doubt. Nothing is written. Exit 2: a wrong call;
  no run folder; no folder of `--repo`; a folder of `--out` that does not exist.

It hides the replay, the layout of each print and the first line of each card.

### Sender: context-send

```text
context-send ask   --run <run folder> [--file <JSON file> | --file -] [--intro-file <text file>] [--print] [--reply-to <message id>] [--attach <file>]... [--pull <ref>]...
context-send stage <stage name> --run <run folder> [--slice S<n>] [--file <text file>] [--print] [--reply-to <message id>] [--attach <file>]... [--pull <ref>]...
context-send slice S<n> --run <run folder> [--print]
context-send say   --run <run folder> --file <text file> [--print] [--reply-to <message id>] [--attach <file>]... [--pull <ref>]... [--done <message id>/<key>]... [--supersedes <message id>/<key>]...
```

- For each message sent it prints one line: the word, the message id, then the id of each record that
  it wrote and that the line can name: `ask` prints the id of each question and of each `sent` status.
  `slice` prints `slice <message id>` and no record id. `stage` prints `stage <message id> <record id>` (the id of its `stage` record), or `stage <record id>`
  where it sent nothing; `say` prints `say <message id>` and no record id. A `status` `withdrawn` that a
  send writes (for a card that the send names, or for a replaced question) prints no id.
- `--print`, no `global.plannotator`, or no `CLAUDE_CODE_SESSION_ID` in the shell: it sends nothing,
  prints the message, and exits 0.
- The variable `CONTEXT_PLANNOTATOR` names the program that sends, default `plannotator`.
- Exit 0: sent, printed, or nothing waited. Exit 1: an item that the checks of a question refuse, a run
  with no thread, a run with no `started` event (`stage`), a round whose blocks hold a path under the
  home folder (the words of `--intro-file`, a free message and an opener are not checked), a round
  that Plannotator took with an answer that names no card for a question, or a
  send that Plannotator refused or that could not run. Exit 2: an unknown word or option, no run folder, a missing file, a file that is no
  JSON list of objects, a name that is no stage of the phase, or a slice that is not `S<n>`. Exit 1 also: `slice` for a name that is no slice of the change, a slice with an open task box or with none, a missing summary file, or a summary that breaks a limit.

Every field, option and exit code is in section 5.11 of
[`REFERENCE.md`](../../skills/context/REFERENCE.md#511-context-send).

It hides the form of each message, the stage opener, the idempotency key and the build of the
checklist.

### Outputs: context-output

```text
context-output draft --run <run folder>
```

- `draft`: writes one file per confirm with `keep` true, an output and no draft yet, into
  `<run folder>/captures/`, named after the summary in kebab case, with a number added when the name
  exists. The first line is its `Target:` line, as the domain-modeling skill writes a capture: the repo
  guide (`AGENTS.md`, else `CLAUDE.md`) for a rule or a check, the file of `repo.glossary` (else
  `GLOSSARY.md`) for a glossary term, and `ADR folder` for a decision record. It appends a `status`
  `drafted` on the confirm, with the path in `ref`, and prints each path.
- Exit 0: done. Exit 1: a draft would hold a home path (nothing is written). Exit 2: a wrong call; no
  run folder.

It hides the draft templates and the map from a confirm to an output.

### Converter: context-convert

```text
context-convert --run <run folder> [--ledger <questions.yaml>] [--dry-run]
```

- `--ledger`: the old ledger; default `questions.yaml` in the run folder. A run whose ledger sits in
  its change folder names it here.
- `--dry-run`: print the counts per record type and write nothing.
- Output: the count of records per type.
- Old steps: an event of the steps `explore` and `propose` maps to `idea`. An event of any other step
  that the `event` type does not list (such as a `runbook-*` step) is refused.
- Exit 0: done. Exit 1: the run folder already holds a `log.jsonl`; the old ledger does not parse; an
  old record maps to no type; an old event names a step it cannot map, with the list of the steps it
  found. Nothing is written for that run. Exit 2: no run folder; no ledger.

It hides the map from the old entry forms to records.

### Config key: global.capture.proposals

- `i2c.yaml`: `global: capture: proposals: confirm | direct | off`; default `confirm`.
- Read by `context-propose` and `context-capture`; the workspace file wins over the repo file.
- `check_config.py` exits 1 for another value or another key under `global.capture` (from change 6, with the version).

## Flows

### A resumed session

1. A week after the last session, the owner starts the step again, for example
   `/idea-to-code:idea <name>`.
2. The session finds the run folder with the lines of `RUN.md`.
3. It runs `context-print resume` and reads it: the idea, where the run stopped and why, the open
   questions and where they wait, the decisions with their why, the second looks, the proposals that
   wait, the leads that Verify noted, and what the Inbox brought.
4. With the switch on, it runs `context-inbox read`, so the answers and comments the owner gave in
   the week are in the log before it acts.
5. It writes an `event` `started`, with the session.
6. It goes on from the open items. It asks no settled question again.

### A question round through the Inbox

1. The agent writes the questions that it can ask now as a JSON list, one object for each question,
   and runs `context-send ask --run <run folder> --file <list>`. The command writes one `question`
   record for each item and checks them all before it writes any.
2. The command forms the message from the records: one block for each open question that has no
   `status` `sent`, in the form of `context-print cards`, with the idempotency key that
   `context-print cards` gives for the same questions, and the checklist of the thread.
3. It sends the message to the run's thread through the script command of Plannotator, writes a
   `status` `sent` for each question that went, with the message id and the key in `ref`, and prints
   one line. The run's thread was linked before the first send: `context-record add event --kind
   thread --thread <thread id> --name <project>/<run>`. When the send fails, the command prints the
   round in the lettered chat form and exits 1; the questions stay, and `context-send ask` with no
   file sends the same round under the same key. With the switch off, or with `--print`, it prints
   and sends nothing.
4. The owner answers the cards and presses Send. Plannotator writes the answers to its own log.
5. The Plannotator plugin wakes the session with the reply. The `prompt` hook runs the reader: it
   matches each card to its question by the card's first line, writes a `status` `sent` for a card
   that no `status` `sent` names yet (the one that `context-send ask` wrote in step 3 stands, and the
   reader writes no second one) and an `answer` with the owner's note as the why, records reactions, comments, verdicts and attachments,
   and adds one line of context naming what it recorded.
6. The `async` hook hands the owner's own words to the proposer, which drops what answers an open
   question and proposes the rest.
7. The agent runs `context-inbox read` (it finds nothing new) and acts on the answers. For an answer
   that picks another choice than the recommended one with no note, it asks the owner for the why and
   records it with `context-record answer`.

No step asks the agent to copy a message id or a key.

### An answer typed in the chat

1. The owner types the answer in the chat: "the first one: the count changes more often than we
   release".
2. The agent runs `context-record answer <question id> --by owner --choice "A key in the service
   config" --why "The count changes more often than we release." --quote "<the owner's words>"`.
3. The agent answers the owner in the chat, with no message to the thread for that answer, and the
   chat line says that the next question goes to the thread. When the question was sent to the
   Inbox, its card stays open there: no skill closes it and the send command has no option to.
4. The `async` hook gave the same words to the proposer. The proposer saw the open question and
   proposed nothing for the answer.

### The phase-end batch of proposals

1. At the end of a phase, before the `ended` event, the agent runs `context-propose transcript`. The
   net reads the phase's stretch of the session and its sub-agents, twice, and proposes each choice
   that no record holds.
2. It runs `context-artifacts transcript` over the same stretch.
3. It runs `context-print batch`, and sends the body to the run's thread with the key, as one
   message.
4. The owner answers each card: keep it as it is, keep it and make it an output, give it another type,
   or drop it.
5. The reader writes a `confirm` per card.
6. The agent runs `context-output draft`. Each confirm that names an output becomes a draft in
   `captures/`, which the write stage takes into the repo through a reviewed change.
7. The agent writes the `event` `ended`.

With `direct`, the batch holds nothing: the records already count, by `model`, and the owner corrects
one with a later record. With `off`, there is no proposer and no batch. With the switch
`global.plannotator` off, the batch goes to the chat with `--chat`, and the agent writes each confirm
with `context-record add confirm`.

### Verify records leads

1. During verify, each lead (a smell or a suggestion that cites no written rule) and each finding that the owner kept goes into the
   debt log of the project, with its entry id (`debt.py`). The debt log is the one list of them.
2. After the explained file of the pass is shown, the agent writes one note for each lead of the report and each
   item outside the change that got a debt entry: `context-record add lead --text "..." --file
   skills/build/SKILL.md:40 --read-at <commit> --found-by "code review" --debt D12`. It runs `context-print resume` first,
   and writes no second note for an id that a `Leads:` line already names.
3. A lead takes no status. The owner picks, fixes, closes or sends a lead through the debt log
   (`debt.py pick`, `close`, `issue`), and the note in the run's log stays as written.

### The write stage prints the decisions

1. The write stage runs `context-record check --settled` and `context-record check --claims`. Either
   finding sends the run back to the grill, as today.
2. It writes the change folder.
3. It runs `context-print decisions --out openspec/changes/<change>/decisions.md`.
4. It runs `context-record check --change openspec/changes/<change>`: no record id leaks into the
   change files, the critical behaviours are named in the requirements, `design.md` keeps its section
   order and seam names, and `decisions.md` equals its print.
5. It moves the run's `evidence/` into the change folder, as today, so that the paths of the
   `Evidence:` fields resolve.
6. It renames the run folder to the name of the change and writes an `event` `rename`.
7. It commits the change folder. The log stays in the run folder; nothing else moves.

## The six changes

The design is cut into six changes, built in this order. Each rests only on the ones before it.
This run writes the design once (this file) and one change folder for each of the six, each on its
own branch, stacked on the branch of the one before. One plan gate covers all six. The ledger of this
run moves into the folder of change 1, and the others name it.

| Change | Delivers | Depends on |
| --- | --- | --- |
| 1. Core, record command and prints | The core library; the type files of `question`, `answer`, `decision`, `claim`, `want`, `like`, `correction`, `critical`, `event` and `status`; `context-record` (`add`, `answer`, `check`); `context-print` (`resume`, `decisions`, `cards`, `autonomy`) | Nothing new |
| 2. Inbox reader, interactions and attachment artifacts | `context-inbox read`; the type files of `interaction` and `artifact`; the card match of questions, with late answers; attachments as artifacts; what the Inbox brought, in the resume print | 1 |
| 3. Artifact extractor | `context-artifacts` (`scan`, `transcript`, `stamp`) for message bodies and transcripts; the reader hands each new message body to it | 1, 2 |
| 4. Hooks, proposer, net, batch and the config key | `context-capture` and its hook config; `context-propose` (`message`, `transcript`); the type files of `proposal` and `confirm`; `context-print batch`; the card match of batch cards; the waiting proposals in the resume print; `global.capture.proposals` read by the proposer and the hooks | 1, 2, 3 |
| 5. Leads, search and outputs | The type file of `lead`; `context-print leads`; `context-search`; `context-output` (`draft`, `issue`); the card match of lead cards; the leads in the resume print (change 6 removed the leads print, the lead cards and `context-output issue`: the debt log lists the leads, and the log holds one note for each); the search plugged into the net's lookup and the batch's "may repeat" line | 1 to 4 |
| 6. The reconcile change | `context-convert`; every skill moved to the new commands; `hooks/compaction.py` and the chief of staff moved to the log; the features of the Build, Verify and Ship changes ported; the old ledger, its tests and its specs removed; the key `global.capture.proposals` in `check_config.py` and the config version raised | 1 to 5, and the release of the Ship change |

Each change brings the type files it is the first to write, so change 1 builds and tests ten types,
not fifteen. All fifteen are in the first release.

Until change 4, nothing writes the log in a real run. In change 4 and 5 the new hooks are in the hook
config, and they find the run through the newest event in a log that names the session; the step
commands write that event with `--session`.

### Beside the old ledger

This section and the next tell the plan of the build as it ran; change 6 has since done what the
next section lists, and the old ledger is gone.

Changes 1 to 5 lived beside the old ledger and changed nothing it did:

- The new code sits in `skills/context/`; the old ledger folder is untouched.
- The tests sit under `maintainer/` beside the tests of the old ledger.
- No skill calls a new command before change 6.
- The Build change goes ahead as planned on the old ledger tool: it adds the criteria of the project's
  test strategy to the critical marks, and links a departure of a writer to the decision it replaces.
  The Verify and Ship changes may add readers of `decisions.md` and a form of finding records. This
  design takes those features in; change 6 ports them.

### Change 6, after Ship

Change 6 ran after the Ship change was released. It:

1. rebased the stack on `main`;
2. converted no run at work (the owner's answer, q111: the live runs stay on the old tool until each resumes after the release); archived ledgers stay as they are;
3. moved every skill to the new commands: the ledger skill becomes `idea-to-code:context`;
   `skills/grilling/LEDGER.md` and `RUN.md`; the Idea skill, `WRITE.md`, `LEVELS.md` and `SECTIONS.md`;
   `SEAM.md` and `AUTONOMY.md`; Build, slice-build and its briefs, failures and fix rounds; Verify, with
   the rule that it records every lead; the owner gates; the Inbox skill, where `cards`, `place` and
   `pull` give way to `context-print cards` and the reader; the chief of staff; research and
   prototype; and the reference docs;
4. ported the features of the changes that landed meanwhile: the Build change's criteria and
   departures, Verify's finding records (to the `lead` type, or to a new type file), and the readers of
   `decisions.md` that Verify and Ship added;
5. moved `hooks/compaction.py` from the run file of the old ledger to the log;
6. removed the old ledger folder, its tests and fixtures, and replaced the specs `ledger-tool`,
   `question-ledger` and the ledger parts of `run-folder` with the specs of the context system;
7. raised the config version for `global.capture.proposals`, to the next free one;
8. ran one live trial of a whole run on the new commands.

### The merge rule

Nothing of the six merges before the Ship change is released. A change finished before then waits on
its branch. After the release, change 6 is the reconcile pass that makes sure no change of the
meantime breaks, and then the six merge, in order.

## Known limits and doubts

The owner settled each decision below; these are the points the design is least sure of.

- **Fifteen types.** Fifteen types at once may be more than the first change can build and test well.
  The design spreads the type files over the changes that first write them.
- **The proposer in agy.** In agy the proposer is off, so a like or a correction said there is never
  proposed. agy has no tested hook at all, so there the system runs only by skill text.
- **Unlinked threads.** A comment the owner makes in a thread that no run linked, such as a general
  thread, is not captured.
- **The config key.** The config session may reshape the global keys before the reconcile pass, so the
  key's name and version may move.
- **Six changes from one run.** The write stage and the plan gate are made for one change. Six folders
  and a stacked branch chain may strain both, and a refine of change 1 ripples through five branches.
- **Plannotator's log is not a promised interface.** It is documented in source comments only. A new
  release may change it; the reader then stops and says so, and capture of the Inbox waits for a fix.
  The card match rests on how Plannotator keys a question by its first line, which its help text does
  not promise either.
- **The model is a hint.** The proposer's type is right as the first record for 77% of messages; the
  net misses about one choice in five, and a different one each pass. The batch, not the model,
  decides what counts. A harder test set (likes, a lasting sentence inside a long order) was not run.
- **Long batches.** The proposer wrote 4.7 candidates per general message. A phase with many owner
  messages gives the owner a long batch.
- **Search finds half.** A repeat in other words is found about half the time, and a repeat that shares
  no words is not found. Search only suggests.
- **Hooks not tried live.** The Inbox wake hook, the `SessionEnd` budget in an interactive session and
  compaction by the harness were not run. A "Send now" reply and a `claude -p` run fire no prompt hook.
- **Delivery is left out.** The ideal design delivers each rule at the moment it applies. The prototype
  could not show that this beats a rule in the guide, and found agents editing through the shell, past
  an edit hook. This system drafts outputs; it does not deliver them.
- **The log is not on GitHub.** Only the prints are committed. A run's full log lives on the machine
  that ran it; a run resumed on another machine finds only the prints.

## Assumptions

No decision settles these points. The design takes each as written; the plan gate may change any.

1. **Command files.** Each command is `skills/context/<command>.py`, run with `python3`; the name
   `context-record` in text is short for that call.
2. **The id form.** `r-` and 12 lowercase base32 characters, time first, unique in the project without
   the lock; a record names a record of another run by the bare id.
3. **`--run`.** Every command takes the full path of the run folder, as the old ledger tool did, and the lines
   of `RUN.md` stay the way to find it.
4. **Home paths.** The core rewrites every absolute path under the home folder to `<home>/` at write,
   and tools expand it on read.
5. **The idea of the run.** It is a `want` with `idea: true`; a new wording is a later `want` that names
   the earlier one.
6. **The second look.** It is computed at replay from `opened_by` and `replaces`, never stored; a keep
   is a `status` `kept` on the decision.
7. **The fields of a question.** Only the ask, the background and the choices are required (from version 3
   also `tests`, through `required_from`; a question of an older version need not hold it). The ledger's
   `predicted_outcome`, `observed`, `thoughts` and `leads_to` are dropped (no reader used them);
   `thoughts` fold into `background`; the predicted answer stays as the optional `predicted`. An answer
   that the agent gave for the owner under the autonomy rule is by `agent` with `delegated: true`, since
   the envelope has no `delegated` value.
8. **Type versions.** A new version of a type adds a field that is not required, or a value, or a field
   with `required_from` set to that version; any other change is a new type.
9. **States.** The states a status may set are listed in the type file of the record it names.
10. **The card match.** The reader matches a card by its normalized first line (the same rule by which
    Plannotator keys it) against every question of the run, open or settled, and every proposal and
    lead of the run; two open questions of a run with the same normalized first line are refused. A
    card answered after its question was settled is an `interaction` `late-answer`, with a `status`
    fault when its pick differs. An answered card of a linked thread that matches nothing of the run
    is never skipped in silence: the reader writes a `status` fault with `part: inbox`, names the card,
    and exits 1, so a change in Plannotator's keying shows at the first reply. After a fault the
    cursor moves past the line, so the fault is recorded once.
11. **The idempotency key.** The card prints give it on standard error, one line.
12. **A pick with no why.** An owner pick of another choice than the recommended one with no note is
    recorded, and the question waits as "needs a why" until a later answer gives it.
13. **Part notes.** "No Inbox", "proposer off" and a hook fault are `status` records with no `about`
    and a `part` field, since no event kind covers them.
14. **The hooks of the first release.** `UserPromptSubmit` (a waiting `prompt` and an `async`
    `propose`), `Stop`, `PreCompact` and `SessionEnd`. No capture on `SubagentStop`: the net reads the
    sub-agents' transcripts at the end of the phase. `hooks/compaction.py` stays as it is until
    change 6; the new `compact` event only runs the reader and names the resume print.
15. **The stretch of the net.** The net reads the session's transcript and its sub-agents' transcripts
    from the phase's newest `started` event, and finds them by the session id in Claude Code's project
    folder; no cursor file marks what it read.
16. **Environment variables.** `CONTEXT_MODEL` names the model command, `CONTEXT_GH` the `gh` command,
    and `CONTEXT_NOW` the clock.
17. **Where drafts go.** `context-output draft` writes into the run folder's `captures/`, in the form
    the domain-modeling skill writes there, so the write stage takes them into the repo.
18. **Where the leads are listed.** The debt log of the project is the one list of leads, outside the
    repo; the log of the run holds a note of each. No leads print and no file `docs/leads.md` exist, and
    nothing about a lead is committed.
19. **Type files by change.** Each change brings the type files it first writes; change 1 holds ten.
20. **The decisions print.** It keeps today's sections and columns, and today's refusal when no agent
    decision holds a doubt. It is no longer printed again by every write.
21. **One check command.** The old ledger's `settled`, claims check and lint folded into
    `context-record check`.
22. **Converted runs.** The old files stay in place, untouched; the converter refuses a run that already
    has a log; the Inbox saves are not converted.
23. **The merge after the reconcile pass.** The six merge in their order; whether one release carries
    all six is left to the release.
24. **The cards of a batch.** Their choices are those in The prints.
25. **No sweep.** The full scan of every summary, which found three more repeat groups at four times the
    cost, is left out of the first release.
26. **The append.** It syncs the line to disk after the flush, and the lock file is `log.lock`.
27. **Phase values.** `idea`, `build`, `verify`, `ship`, or `none` outside a step.
28. **Open questions go to the proposer.** The proposer gets the run's open questions with each owner
    message, and drops a candidate that answers one.

## Sources

The evidence of the run `ledger-system`. The write stage moved the folders into the folder of change
1, so they sit in `openspec/changes/context-core/evidence/`. Each has a `README.md`.

- `01-ledger-today`: the ledger's data model, commands, readers, tests and specs on `main`.
- `02-ledger-in-use`: 19 ledgers, 13 run files and the transcripts that call the old tool: which
  fields and commands are used, and the errors.
- `03-parallel-work`: the changes that touch the ledger in parallel (workspace, Build, Verify, Ship,
  reporting) and the config versions they claim.
- `04-plannotator-log`: Plannotator's own record of the Inbox, by field name.
- `05-proto-message-sorting`: the prototype of the proposer and the transcript net.
- `06-proto-similarity-search`: the prototype of the search.
- `07-proto-hooks`: the prototype of the capture hooks, with latency.
- `08-proto-rule-delivery`: the prototype of a rule delivered at the edit.
- `09-proto-artifact-mentions`: the prototype of the artifact extractor.
- `10-plannotator-research`: Plannotator's source: the files, the ways out, how a reply reaches a
  session; with `schema-notes.md`, the field names seen.

The decisions themselves are in the run's `decisions.md`, in the same folder
(`openspec/changes/context-core/decisions.md`), and the ideal design this one builds on is
[The capture system](capture-system.md).
