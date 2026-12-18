## Context

Plannotator writes every record of the Inbox to append-only JSONL files under its data folder, with one `seq` counter across the whole Inbox. Each line is `{v, seq, at, kind, id, record}`, a full snapshot of one record. The owner asked Plannotator to capture what the owner does there, so no wrapper is needed: this change reads those files and turns what changed into records of the run's log. The files are documented only in Plannotator's source comments, so the reader checks the version of every line and stops when the format breaks.

Change 1 (`context-core`) brings the core library and `context-record`; it is not archived yet. This change uses its append, replay and type check, and adds only its own capability.

## Goals / Non-goals

Goals:

- `context-inbox read` writes the records of a linked thread: reactions, comments, annotations, verdicts, answers, statuses and attachments.
- The two type files `interaction` and `artifact`.
- A card is matched to a question of the run by its first line, open or settled: a card of a settled question is a late answer, and an answered card that matches none is a fault.
- The resume print shows what the Inbox brought.
- A format break stops the read and writes no record; each line read of a linked thread, that line included, is still copied raw to `inbox/<thread id>.jsonl`.

Non-goals:

- The hooks that run the reader, the extractor of artifacts in message bodies and the proposer (changes 3 and 4).
- Any write to Plannotator, and any capture of a thread that no run linked.
- A documented feed from Plannotator, which the owner asked for and which would later replace this reader.

## Decisions

The decisions of the six changes of the context system are in `openspec/changes/context-core/decisions.md`; the design is `docs/design/context-system.md`.

## Risks

- Plannotator's files are not a promised interface and the engine changed once already. The format check stops the read, and nothing wrong enters the log.
- The card match rests on how Plannotator keys a question by its first line, which its help text does not promise. The fault on an unmatched answered card shows a change at the first reply.
- The fixtures cover Plannotator 0.29.29 only. A newer release is caught by the format check, or by the real-Inbox test where Plannotator is installed.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The Inbox reader | Its command line against fixture copies of Plannotator's JSONL (field names only, made-up text), with a v2 line and a deleted thread; plus the real Inbox in a scratch data folder where Plannotator is installed | A format change and a wrong record | Releases of Plannotator newer than the fixtures | Plannotator's data folder: fixture copies, and the real Inbox where Plannotator is installed |
| The record command | Its command line on a scratch run folder: each record type, the refusals with exit 1 and 2, the output an agent reads | What agents call | Nothing the core tests do not hold | none |
| The prints | Their command line on fixture logs, compared with expected files: here the part of the resume print that the Inbox brought; each print checked for no home path | What a resumed session reads of the Inbox | Layout taste | none |

## Interface sheet

Settled at Program design.

### The Inbox reader

```text
context-inbox read --run <run folder> [--data-dir <folder>] [--budget <seconds>]
```

- `--run`: the full path of the run folder.
- `--data-dir`: Plannotator's data folder; default `PLANNOTATOR_DATA_DIR`, else `<home>/.plannotator`.
- `--budget`: the time in seconds that the read may take; no limit when left out. Past it, the reader reads no further line, writes the cursor for the lines it consumed, and exits 0; the next read goes on from there. The capture hooks of change 4 pass it, so a hook never stops the reader in the middle of an append.
- Order: the run must have linked its thread with an `event` of kind `thread`; a read before that writes nothing.
- Output: one line per record written (`<id> <type> <kind or state>`), then `cursor <seq>`.
- Exit 0: done, also with nothing new, with no linked thread, and with no Plannotator data folder (it then writes the `status` `off` once per run).
- Card match: each card of a linked thread is matched by its normalized first line against every question of the run, open or settled; the open one wins a tie. A card answered after its question was settled is written as an `interaction` of kind `late-answer` that names the question.
- Exit 1: a format break; the line's `seq`, kind and the missing or changed field on standard error; no record written and the cursor unchanged. Also exit 1 when an answered card of the linked thread matches no question of the run, or is a late answer whose pick differs from the settled answer (or whose question has no answer): the records before it are written, one `status` fault with `part` `inbox` names the card (and the settled answer), the card is listed on standard error, and the cursor moves past its line, so the fault is recorded once.
- Exit 1 also for a malformed line: a line that ends with a line break and is not JSON or has no whole-number `seq`. One `status` fault with `part` `inbox` names the file and the sha256 of the line, the line is skipped and the read goes on; the same line gets no second fault. A last line with no line break is skipped with no fault.
- Project: the root of the primary checkout, found as the run folder is found (`RUN.md` of the `idea-to-code:grilling` skill): the folder that `core.worktree` of the shared git folder names, else the folder that holds the shared `.git` folder, else the top of the checkout.
- Dedupe: one key per Plannotator record and target (a reaction, a card's status, answer, late answer or fault, a verdict on the review or on one attachment, an attachment, a malformed line), checked against the sources of the log, so that a later line of the same record, and a line that a read cut short already turned into a record, writes nothing twice. A card whose answer settled its question earlier in the same read is a late answer, as across two reads.
- Exit 2: no run folder; a `--data-dir` that does not exist.
- Files: it reads Plannotator's `messages.jsonl`, `questions.jsonl` and `annotations.jsonl` and the run's `log.jsonl`; it writes the log, `inbox-cursor.json` and `inbox/<thread id>.jsonl`.
- Budget: the lines of every project that names the root are read in one `seq` order, so a read that its budget stops leaves no unread line below the cursor.

It hides Plannotator's file layout and line form, the project key, the cursor, the dedupe key, the card match, the recovery after a deleted thread and the dedupe.

### The record command

Each new type is a type file, and its options come from the file. The `size` of `artifact` brings one new field type to the core, `integer`: the type check refuses a value that is not a whole number, and `context-record add` writes the option as a number.

```text
context-record add interaction --kind reaction|comment|annotation|verdict|late-answer --of <place>
                               [--text <text>] [--words <words>] [--reaction <label>]
                               [--verdict approved|changes_requested] [--pick <label or words>]
                               [--about <question id>]
context-record add artifact --kind attachment|url|path|commit|pr_or_issue|claude_artifact|other
                            --location <as written> --normalized <form>
                            [--subkind <v>] [--author owner|agent|tool|session] [--in-fence]
                            [--maybe-example] [--ambiguous] [--candidates <v>]... [--repo-assumed]
                            [--exists] [--mtime <v>] [--is-dir] [--repo <owner/repo>]
                            [--state pending|open|closed|merged|unknown] [--name <v>]
                            [--size <n>] [--media-type <v>] [--sha256 <v>] [--about <artifact id>]
```

- `normalized` of an attachment is its path, with the home folder as `<home>/`.
- `candidates` is a list: the option is given again for each path.
- `about` of an artifact names the earlier `artifact` record of the same place whose state it stamps.

Exit codes are those of `add`: 1 for a missing required field or a value not allowed, 2 for an unknown field.

## Libraries

Settled at Program design.

none. The standard library and PyYAML, which the repo has, are enough.

## Docs

Settled at Slices and tests.

No skill calls the reader before change 6, and change 6 moves the skills and the reference docs to the new commands. This change corrects `docs/design/context-system.md`, the design of the context system, where the built reader and the field type `integer` made it false.

### New

none

### Changed

- `docs/design/context-system.md`: the status of the change, the reader, its interface sheet and the type files.

### Retired

none

### Removed

none

## Slices

### S1: A settled reaction becomes a record
Delivers: scenarios "The project is found by its root", "A line of a thread that no event links is ignored", "A settled reaction is recorded", "The cursor file records the read", "A second read writes nothing", "A read leaves the Plannotator files as they were", "An interaction with a kind and an of is accepted", "An interaction without an of is refused", "An interaction of an unknown kind is refused", "Each line of a linked thread is copied raw", "A line of an unlinked thread is not copied".
Seam: The Inbox reader; The record command
May affect: none
Depends on: none
Done when: a fixture Inbox with a linked thread and one settled reaction gives one `interaction` record, the line `cursor <seq>` and an `inbox-cursor.json`, and a second read writes nothing.
Evidence: ../context-core/evidence/04-plannotator-log/README.md (the files, the line form and the `ack` fields; outside tool); ../context-core/evidence/10-plannotator-research/README.md (the project key, the settled-reaction rule and the cursor; outside tool); ../context-core/evidence/10-plannotator-research/schema-notes.md (the field names seen; outside tool)

### S2: The reader stops on an unknown format
Delivers: scenarios "A line of version 2 stops the read", "An unknown kind in a file it reads stops the read", "A known record without a field the reader relies on stops the read", "A field the reader does not know is ignored", "A line that stops the read is still copied".
Seam: The Inbox reader
May affect: none
Depends on: S1
Done when: a fixture with a line of `v` 2, a fixture with an unknown kind and a fixture with a question missing `prompt` each give exit 1, the `seq`, kind and field on standard error, no new record and an unchanged cursor.
Evidence: ../context-core/evidence/10-plannotator-research/README.md (the `v` rule, the unknown-kind rule and "fields are only ever added"; outside tool)

### S3: A card is matched to an open question
Delivers: scenarios "A card matches the question with the same first line", "Case, emphasis marks, spacing and closing punctuation are set aside", "A card seen again gets no second status".
Seam: The Inbox reader
May affect: none
Depends on: S1
Done when: a fixture thread with a card whose first line differs from the `ask` only in case, emphasis, spacing and closing punctuation gives one `status` `sent` with `<message id>/<key>` in `ref`.
Evidence: ../context-core/evidence/10-plannotator-research/schema-notes.md (the question record: `id`, `key`, `prompt`; outside tool)

### S4: A sent answer becomes an answer record
Delivers: scenarios "A sent pick becomes an owner answer", "A sent answer in the owner's own words becomes an other answer", "A pick that is saved and not sent is not recorded", "A skipped question stays open", "A pick of another label with no note is written", "Each change of a record is written once".
Seam: The Inbox reader
May affect: none
Depends on: S3
Done when: a fixture question with three snapshots (unanswered, saved, sent) gives one `status` `sent` and one `answer` by `owner` with the note as `why` and `quote`.
Evidence: ../context-core/evidence/10-plannotator-research/README.md (the question record, `sent_reply_id`, drafts; outside tool)

### S5: An unmatched answered card is a fault
Delivers: scenarios "An unmatched answered card writes a fault and exits 1", "Records before the unmatched card stay", "A fault is recorded once".
Seam: The Inbox reader
May affect: none
Depends on: S4
Done when: a fixture with an answered card that matches no question of the run gives exit 1, one `status` fault with part `inbox`, the card on standard error and the earlier records in the log, and a second read gives exit 0 and no second fault.
Evidence: none

### S6: Comments, annotations and verdicts become interaction records
Delivers: scenarios "A sent comment on message text becomes a comment", "A sent comment on a file of an attachment becomes an annotation", "A comment on a file of a guided review becomes an annotation", "A review verdict on a reply becomes a verdict", "A verdict on an attachment becomes a verdict", "A removed or unsent comment is not recorded", "A reaction that was undone is not recorded".
Seam: The Inbox reader
May affect: none
Depends on: S1
Done when: fixture lines of each of the three annotation targets, a review verdict and an attachment verdict give one `interaction` each, and a removed comment, an unsent comment and an undone reaction give none.
Evidence: ../context-core/evidence/10-plannotator-research/README.md (the three targets of an annotation, `removed_at`, `sent_reply_id`, the verdict fields; outside tool)

### S7: An attachment becomes an artifact record
Delivers: scenarios "An attachment of an agent is recorded", "An attachment of the owner is recorded", "An artifact record holds no content and no home path", "An artifact with its required fields is accepted", "An artifact of an unknown kind is refused", "A later artifact record stamps an earlier one".
Seam: The Inbox reader; The record command
May affect: none
Depends on: S1
Done when: a fixture message with one attachment gives one `artifact` of kind `attachment` with the path as `<home>/...`, and `context-record add artifact` refuses an unknown kind.
Evidence: ../context-core/evidence/04-plannotator-log/README.md (the attachment fields; outside tool)

### S8: A deleted thread is not read twice
Delivers: scenarios "A smaller file is read from the start", "A seq file below the cursor is read from the start", "A read cut short writes no record twice", "A read stops at its budget".
Seam: The Inbox reader
May affect: none
Depends on: S1
Done when: a fixture Inbox read once, then rewritten without one thread's lines, gives no second record for any line that the log already names, and a new line gives its record once.
Evidence: ../context-core/evidence/10-plannotator-research/README.md (the rewrite on deletion and the floor in `seq.json`; outside tool)

### S9: No Inbox, no thread and wrong calls
Delivers: scenarios "A read before a thread is linked writes nothing", "No data folder writes one off note", "A data-dir that does not exist exits 2", "A missing run folder exits 2".
Seam: The Inbox reader
May affect: none
Depends on: S1
Done when: a read with no linked thread writes nothing, two reads with no data folder write one `status` `off`, and a missing `--data-dir` or run folder exits 2.
Evidence: none

### S10: A real Inbox is read
Delivers: scenario "A real Inbox in a scratch data folder is read".
Seam: The Inbox reader
May affect: none
Depends on: S2
Done when: with Plannotator installed, a message and a reaction written to a scratch data folder give exit 0 and one `interaction`, and the test is skipped where Plannotator is not installed.
Evidence: ../context-core/evidence/04-plannotator-log/README.md (the real layout under `<home>/.plannotator/inbox/projects/<key>/`; outside tool)

### S11: A card answered after its question was settled
Delivers: scenarios "A late answer with the same pick", "A late answer with another pick", "A late answer on a dropped question".
Seam: The Inbox reader
May affect: none
Depends on: S5
Done when: a fixture card answered after its question was settled in the chat gives one `interaction` of kind `late-answer`, and with another pick also one `status` fault naming both answers and exit 1.
Evidence: ../context-core/evidence/10-plannotator-research/README.md (a card stays answerable in the Inbox after the run settled its question; outside tool)

### S12: The resume print shows what the Inbox brought
Delivers: scenarios "The Inbox brought an answer and a reaction", "The Inbox was not read".
Seam: The prints
May affect: none
Depends on: S4
Done when: `context-print resume` on a fixture run with an Inbox answer, a reaction and a cursor file lists both records and the last `seq`, and says that the Inbox was not read when the run has no cursor file.
Evidence: none
