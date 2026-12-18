## Why

The owner works in the Plannotator Inbox. The answers, notes, reactions, comments, verdicts and attachments there are the largest part of what the owner says during a run, and today none of it reaches a record of the run except a pick that an agent copies by hand. Plannotator already writes all of it to its own append-only log. This change reads that log and turns it into records, so that a resumed session finds what the owner did in the Inbox.

This is change 2 of the six that build the context system (`docs/design/context-system.md`). It rests on change 1 (`context-core`), which brings the core library and `context-record`. It is not archived yet. This change adds its own capability, `context-inbox`, and adds requirements to change 1's capabilities `context-log`, `context-record` and `context-print`.

## What Changes

- Add the command `context-inbox read --run <run folder> [--data-dir <folder>] [--budget <seconds>]`.
- Add the type files of `interaction` and `artifact` to `skills/context/context_core/types/`.
- Match each card of a linked thread to a question of the run, open or settled, by its normalized first line. A card answered after its question was settled is an `interaction` of kind `late-answer`, with a `status` fault and exit 1 when its pick differs. An answered card that matches no question writes a `status` fault and exits 1. After a fault the cursor moves past the line.
- Show in `context-print resume` what the Inbox brought since the run's newest event, and the last `seq` read.
- Record each attachment of a linked thread as an `artifact` record of kind `attachment`, from Plannotator's structured fields only.
- Keep `inbox-cursor.json` in the run folder: the last `seq` read, the floor of `seq.json`, the size of each file read and the Plannotator version.
- Check the format of every line read. A line of another version, an unknown kind, or a known record without a field the reader relies on stops the read with exit 1 and writes no record; the line is still copied to the raw thread.
- Write one `status` note `part: inbox`, `state: off` per run when there is no Plannotator data folder.

Out of scope:

- The hooks that call the reader (change 4), and the extractor that reads message bodies for artifacts (change 3).
- The records of cards of a phase-end batch and of a leads list: their types come in changes 4 and 5, which add those card matches.
- Any wrapper around Plannotator's tools, any call of `read_thread` as a session, and any write to Plannotator's files.
- Capture of a thread that no run linked.

## Capabilities

### New Capabilities

- `context-inbox`: the Inbox reader, its card match, its cursor and format check, and the `interaction` and `artifact` types it writes.

### Modified Capabilities

- `context-print`: ADDED the part of the resume print that shows what the Inbox brought. Change 1 is not archived, so no requirement of its capabilities is modified.

## User stories

- As the owner, I want my answers, notes and reactions in the Inbox written to the log of the run, so that a session resumed a week later knows them.
- As the owner, I want a comment or a verdict I gave in the Inbox kept as a record, so that no agent asks me the same thing again.
- As an agent, I want the reader to match a card to my question by its first line, so that I never copy a message id or a key.
- As a maintainer, I want the reader to stop and say so when Plannotator changes its format, so that no wrong answer enters the log.
- As the owner, I want each attachment I send or receive recorded by its place, so that the place of an artifact is not lost.

## Impact

- New: `skills/context/context-inbox.py`, `skills/context/context_core/types/interaction.yaml` and `artifact.yaml`.
- Changed, in change 1's files: the `resume` print in `skills/context/context-print.py`, the field type `integer` in `skills/context/context_core/__init__.py` and its option in `skills/context/context-record.py`, and the type test in `maintainer/test_context_core.py`, which now lets later type files load.
- New tests `maintainer/test_context_inbox.py` and fixtures under `maintainer/fixtures/context/inbox/`.
- Reads files of Plannotator's data folder; writes the log, `inbox-cursor.json` and `inbox/<thread id>.jsonl` of one run folder. The first build commit carries a claim update in change 1's ledger, `openspec/changes/context-core/questions.yaml`.
- No new library.
