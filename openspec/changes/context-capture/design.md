## Context

This is change 4 of the six that build the context system of `docs/design/context-system.md`. Changes 1 to 3 give the core, the record command, the prints `resume`, `decisions`, `cards` and `autonomy`, the Inbox reader and the artifact extractor. Nothing in them runs on its own. This change makes capture run on its own and sorts what no one wrote down.

Four parts are built here:

- `context-capture`, the entry of the plugin hooks, with the events `prompt`, `propose`, `stop`, `compact` and `end`. The hook config of the plugin is `.claude-plugin/hooks.json`, named by the field `hooks` of `.claude-plugin/plugin.json`. The compaction hooks already in it stay.
- `context-propose`, with `message` for one owner message and `transcript` for the stretch of a phase. It calls a model through the command in `CONTEXT_MODEL`. Without one, it is off, as in agy.
- The type files of `proposal` and `confirm`, and `context-print batch`, the cards of the phase-end batch.
- The config key `global.capture.proposals` in `skills/setup/check_config.py` and its docs.

Until change 6 moves the skills, no run holds an `event` that names a session, so the hooks find no run and write nothing in real use. The tests make such a run on a scratch folder.

The change adds only requirements to the capabilities of changes 1 to 3 (`context-print`) and to `project-config`. It creates `context-capture` and `context-propose`.

## Goals / Non-goals

Goals:

- A hook that never runs message text and never blocks a prompt.
- A proposal for each lasting want, like or correction that the owner says, and for each choice of the agent that no record holds.
- One batch of cards at the end of a phase, where the owner decides what counts.
- A key that sets whether a proposal waits, counts at once or is not made.

Non-goals:

- The search and the "may repeat" line of a card: change 5. A batch card of this change has no such line.
- The outputs that a confirm names (`context-output`): change 5.
- The config version for the key: change 6 gives it the next free number. The key is added with no new version, no step of `migrate_config.py`, no section of `MIGRATE.md` and no fixture under `maintainer/fixtures/setup-version/`.
- A hook for agy, and any change to `hooks/compaction.py`.
- The quality of the model. The labelled set of the prototype is run by hand.

## Decisions

The decisions of the six changes of the context system are in `openspec/changes/context-core/decisions.md`; the design is `docs/design/context-system.md`.

## Risks

- A hook adds about 2 seconds when it waits on a model, so the model call runs only in the `async` hook (`propose`). The waiting hooks call no model.
- A "Send now" reply that lands in a running turn, and any reply in a `claude -p` run, fire no prompt hook. The turn-end reader still records the answers; the proposer misses the words.
- The model sorts but does not decide. Its type is the first record's right type in about three of four messages, and one pass of the net misses about one choice in five. The batch decides what counts.
- A phase with many owner messages gives a long batch: the model wrote 4.7 candidates per general message.
- Not tried live: the hook on an Inbox wake, the 1.5-second budget of `SessionEnd` in an interactive session, and compaction started by the harness. One live headless trial runs at verify.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The capture hooks | Each hook script fed the stdin JSON fixtures recorded in the hooks prototype, including message text with shell characters; plus one live headless trial at verify | What a hook writes, and that it never runs text | Changes of the harness that the fixtures do not hold, which the live trial shows | Claude Code, which calls the hook; a stub stands in for the hook input |
| The proposer and the transcript net | Their command line with a stub model command named by the environment variable `CONTEXT_MODEL`; model quality is an evaluation on the labelled set of the prototype, run by hand, not a test | The flow: the proposed record, the owner quote kept, no double of an answered question | The quality of the model, which no test can lock | The model command (`claude -p`); a stub stands in |
| The prints | Their command line on fixture logs, compared with expected files: here the phase-end batch cards; each print checked for no home path and no message text beyond the owner quotes it is meant to show | The content of a card and the privacy mark | Taste about layout | none |
| The config key | The command line of `check_config.py` on fixture `i2c.yaml` files, as the config tests do today | An unknown value and the default | Nothing the key does | none |
| The Inbox reader | Its command line against fixture copies of Plannotator's JSONL (field names only, made-up text), with a v2 line and a deleted thread; plus the real Inbox in a scratch data folder where Plannotator is installed | That an answered batch card becomes a `confirm` on its proposal | Releases of Plannotator newer than the fixtures | Plannotator's files, as fixture copies |

## Interface sheet

Settled at Program design.

### The capture hooks

```text
context-capture prompt | propose | stop | compact | end
```

- Input: the hook's JSON on standard input (`session_id`, `prompt`, `transcript_path`, `cwd` and the other fields of the event).
- The run: the run folders of the project are found from the `cwd` of the input by the lines of `skills/grilling/RUN.md`, and the run of the session is the one whose newest `event` names `session_id`.
- Registered in the plugin hook config `.claude-plugin/hooks.json`, each entry with a `timeout` in seconds: `UserPromptSubmit` calls `prompt` (5) and, with `async: true`, `propose` (the default timeout); `Stop` calls `stop` (10); `PreCompact` calls `compact` (10); `SessionEnd` calls `end` (2).
- Budget: each event keeps its own budget below its timeout (`prompt` about a second, `end` 1.5 seconds) and starts no new call past it, so the harness never stops it in the middle of an append. Records are appended whole or not at all; a read cut short goes on at the next event.
- Calls, each `context-inbox read` with `--budget` below the hook's timeout: `prompt` runs `context-inbox read` and `context-artifacts scan --no-stamp` on the owner's text; `propose` runs `context-propose message` and then `context-artifacts stamp`; `stop` runs `context-inbox read` and `context-artifacts stamp`; `compact` runs `context-inbox read`; `end` runs only `context-inbox read`, the cheapest read, and stops early at its budget. No `gh` runs in a waiting `prompt` hook.
- Output: for `prompt`, a `hookSpecificOutput` with one `additionalContext` line when it recorded something, the reader stopped on a format break, or the reader wrote a card fault; for `compact`, one line on standard output that names the resume print; otherwise nothing.
- Exit: always 0. A hook that exits 2 would block the prompt.
- It reads `global.capture.proposals` and skips `propose` when it is `off`.

It hides the filter of harness prompts, the parse of an Inbox wake, the run of the session, the time budget, and the calls of the reader, the extractor and the proposer.

### The proposer and the transcript net

```text
context-propose message --run <run folder> --source <kind>:<ref>
context-propose transcript --run <run folder> [--session <id>] [--since <time>]
                           [--passes <n>] [--rules <file>]
```

- `message`: the owner's text on standard input.
- `transcript`: `--session` defaults to `CLAUDE_CODE_SESSION_ID`; `--since` defaults to the time of the phase's newest `started` event; `--passes` defaults to 2; `--rules` names a file of the rules that dictate choices, one per line.
- Environment: `CONTEXT_MODEL`, the model command (a stub in tests).
- The key: read from the `i2c.yaml` of the checkout of the current folder and from its workspace file, the workspace file first, as `context-print autonomy` reads them with no `--repo`.
- `direct`: the record of the proposed type, by `model`; a candidate of type `unsure` has no type to write, so it stays a proposal and waits for the batch.
- The net drops a candidate whose ask equals the ask of a `decision` or a `question` of the run, with case, emphasis marks, spacing and closing punctuation set aside, as the question check of `context-record` does.
- Output: one line per record written (`<id> proposal <type>`, or `<id> <type>` in `direct` mode); `off` alone when the key is `off` or no model command exists.
- Exit 0: done, also when off. Exit 1: the model's reply is not the JSON the prompt asks for, or the model command failed; nothing written. Exit 2: no run folder; no transcript for the session; no text on standard input.

It hides the prompts, the model's reply form, the union of passes, the drop of dictated and recorded choices, and the effect of the config key.

### The prints

Only the subcommand that this change adds is on this sheet. The others are on the sheets of changes 1 and 5.

```text
context-print batch --run <run folder> [--phase <phase>] [--chat]
```

- `--phase`: default, the step of the run's newest `started` event.
- `--chat`: the lettered chat form, for the switch `global.plannotator` off.
- Inbox form: standard output holds the message body; standard error holds one line `idempotency_key: <key>`, to pass to the send, so a repeated send is one message.
- Exit 0: done; it prints nothing when nothing waits. Exit 1: the print would hold a home path; nothing is written. Exit 2: no run folder.

It hides the replay, the layout of the print and the first line of each card.

`resume` also lists the proposals that wait, each with its type and summary.

### The Inbox reader

The command line of `context-inbox read` does not change. It now matches an answered card by its first line against the batch cards of the proposals of the run too, and writes a `confirm` that names the proposal: keep as it is gives `keep` true and `output` `none`; keep and make it a rule, a check, a decision record or a glossary term gives `keep` true and that output; drop gives `keep` false; the owner's own words give `keep` true, the words as `why`, and the `type` when the words name one of the types. The note is the `why`. A batch card is matched, so it is never the fault of a card that matches nothing.

### The config key

- `i2c.yaml`: `global: capture: proposals: confirm | direct | off`; default `confirm`.
- Read by `context-propose` and `context-capture`; the workspace file wins over the repo file.
- `check_config.py` exits 1 for another value or another key under `global.capture`.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- The capture hooks, the proposer, the transcript net and the phase-end batch: what each does and when it runs, in `docs/reference/optional-parts.md`.
- The key `global.capture.proposals` with its three values and its default: `skills/setup/CONFIG.md`.

### Changed

- The key table of the `global` block lists the new key. Search the docs for `global.autonomy` and `global.compaction_hooks` to find each table: `skills/setup/CONFIG.md`, `examples/i2c.yaml`, `docs/reference/optional-parts.md`.
- The hooks of the plugin are now more than the compaction hooks. Search the docs for `compaction_hooks` and `hooks.json`.
- `skills/context/REFERENCE.md`, kind reference, reader the agent and the owner: add the part of this change, from the code, in the form of the parts of changes 1 to 3: the capture hooks and their events, `context-propose` (`message`, `transcript`), the type files of `proposal` and `confirm`, `context-print batch`, the new card match, the waiting proposals of the resume print, and the key `global.capture.proposals`; and move each of them out of its list "Not built yet".

### Retired

none

### Removed

none

## Slices

### S1: A message becomes a proposal and a card
Delivers: Shell characters in a message reach the model on standard input; The five events are registered; The compaction hooks stay registered; A typed prompt goes to the proposer; A proposal with its required fields is accepted; A general message becomes a proposal; A proposal waits when no key is set; A waiting proposal gets one card
Seam: The capture hooks; The proposer and the transcript net; The prints
May affect: maintainer/test_compaction_hooks.py
Depends on: none
Done when: a typed prompt fed to `context-capture propose` with a stub model command writes one `proposal` record to the log of a scratch run, and `context-print batch` prints one card for it.
Evidence: ../context-core/evidence/05-proto-message-sorting/README.md settles that a small model sorts a message into candidate records with the owner's words; ../context-core/evidence/07-proto-hooks/README.md settles which hook events fire, that the async hook adds no wait and that the harness makes prompts of its own (outside tool)

### S2: The key sets what a proposal does
Delivers: Each value passes; The key is absent; Another value; Another key under capture; Capture is no mapping; The key is in the list; The workspace file states the key; A file at the current version holds the key; Direct writes the record itself; Off writes nothing; The workspace file wins; Direct leaves an unsure candidate waiting; Propose does nothing when proposals are off
Seam: The config key; The proposer and the transcript net; The capture hooks
May affect: maintainer/test_check_config.py; maintainer/test_config_doc.py
Depends on: S1
Done when: `check_config.py` accepts each of the three values and refuses any other, and `context-propose message` writes a proposal, a record by `model` or nothing as the key says.
Evidence: none

### S3: The proposer sorts, and stops cleanly
Delivers: The model gets the open questions; An answer to an open question is not proposed; An unsure candidate; No model command; A second call writes no second status; A reply that is not JSON; A model command that fails; No text; No run folder
Seam: The proposer and the transcript net
May affect: none
Depends on: S1
Done when: `context-propose message` drops an answer to an open question, writes `unsure` for a type it cannot tell, and ends with exit 0, 1 or 2 as the specs say for each fault.
Evidence: ../context-core/evidence/05-proto-message-sorting/README.md settles that the model separates lasting content from a one-off order and often cannot give the one right type

### S4: The transcript net
Delivers: No transcript; The union of two passes; The sub-agent transcripts are read; The stretch starts at the phase start; A rule line reaches the model; A recorded choice is dropped; An unrecorded choice becomes a decision proposal
Seam: The proposer and the transcript net
May affect: none
Depends on: S2; S3
Done when: `context-propose transcript` on a fixture transcript with a sub-agent writes one `decision` proposal for each choice that no record or rule holds.
Evidence: ../context-core/evidence/05-proto-message-sorting/README.md settles that one pass of the net misses some choices and the union of two passes finds more, and that part of what it lists is dictated or routine

### S5: The hook events
Delivers: An Inbox reply goes to the proposer with its message id; The prompt event reports what it recorded; A format break shows as one line; A card fault shows as one line; The prompt event runs no gh; The extractor gets the owner's text on standard input; A task notification is skipped; The stop event runs the reader; The stop event stamps the pending mentions; The end event runs the reader; The compact event runs the reader and names the resume print; Each hook entry has its timeout; A hook stops at its budget and writes nothing partial; A failing proposer becomes a fault record; A session with no run writes nothing; Unreadable input exits 0
Seam: The capture hooks
May affect: maintainer/test_compaction_hooks.py
Depends on: S1
Done when: each event fed its stdin JSON fixture exits 0 within its timeout, writes the records the specs name, whole, and prints the one line they name.
Evidence: ../context-core/evidence/07-proto-hooks/README.md settles the stdin fields of each event, the filter for harness prompts, the wake of an Inbox reply and the budget of `SessionEnd` (outside tool)

### S6: The confirm and the whole batch
Delivers: A proposal with another type is refused; A waiting proposal fails the settled check; The resume print lists the proposals that wait; A confirm that keeps a proposal is accepted; A confirm of a record that is no proposal is refused; A drafted status is allowed on a confirm; A confirmed proposal gets no card; Only the phase asked for; The choices of a card; Nothing waits; Direct mode leaves no batch; The same key for the same batch; A new proposal changes the key; The chat form; A home path in a quote
Seam: The prints; The proposer and the transcript net
May affect: none
Depends on: S1; S2
Done when: `context-print batch` prints a card only for a proposal of the phase that no confirm names, with the six choices, and a record that holds a home path makes it exit 1.
Evidence: ../context-core/evidence/05-proto-message-sorting/README.md settles the number of candidates per message, so the length of a batch, and that the type is a default the owner may change

### S7: The owner's word on a batch card becomes a confirm
Delivers: A keep card becomes a confirm; A card that makes a rule; A drop card; A batch card is no fault; A card answered in the owner's own words
Seam: The Inbox reader
May affect: none
Depends on: S6
Done when: `context-inbox read` on a fixture thread with answered batch cards writes one `confirm` per card with the `keep`, `output` and `type` that the pick gives, and no fault.
Evidence: ../context-core/evidence/10-plannotator-research/README.md settles the question record and how a sent answer holds the pick and the note (outside tool)
