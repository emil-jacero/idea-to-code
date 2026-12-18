# Plannotator's own record of the Inbox

Side step of run `ledger-system`, 2026-12-12. Read-only. Only field names were read, no content.
Plannotator 0.29.29.

## Documented surfaces

- `plannotator inbox export-decisions --thread <id> [--format md|html] [--out <file>]`
  (`plannotator inbox --help`, Commands and flags). Output starts with
  `<!-- plannotator-decisions v1 thread=<id> -->`: a versioned form. For each question it gives
  the options with pros and cons, the pick, "took the recommendation" or "chose differently",
  the owner's note, the context, Stakes, Held up, the asked and answered times. Tried on thread
  msg_01M97S3XJNWTKG8RX3X09SMB79: 42 decided, 4 other, 62 KB of markdown.
  It holds no comment on message text, no reaction and no annotation of a file.
- `read_thread` (MCP and `plannotator inbox call`): messages in full with `ack` (reaction),
  attachments, questions with answers; `format: full` gives the full records.

## Undocumented: the project log on disk

`<home>/.plannotator/inbox/projects/<project>/` holds append-only JSONL files. Every line has the
envelope `{v, seq, at, kind, id, record}`; all lines seen are `v: 1`.

| File | kind | Lines (idea-to-code) | Holds, by field name |
| --- | --- | --- | --- |
| messages.jsonl | message | 2,197 | body, author (host, kind, name, session), thread_id, reply_to, attachments, ack (reaction: label, at), review_verdict, review_comments_of, own_words, person_read_at, supersedes, created_at |
| questions.jsonl | question | 2,780 | prompt, key, kind, answer (selected, note, other, text, skipped), picked_at, picked_by, sent_reply_id, superseded_by, holds_up, stopped |
| annotations.jsonl | annotation | 24 | annotation, attachment_id, path, message_id, thread_id, version, removed_at, sent_reply_id |
| cards.jsonl | card | 547 | the Board |
| steps.jsonl | steps | 421 | thread checklists |
| pulls.jsonl | thread_pull | 62 | linked pull requests |

Each line is a new revision of a record (same `id`, higher `seq`), so the file is an event log.

### Artifact metadata is already there

Each attachment record holds `path`, `named_path`, `name`, `kind`, `media_type`, `size`,
`sent_at`, `sent_mtime`, `sent_sha256`. That is the location, the time and a content hash, with
no content. URLs and paths named inside a message body are only in `body` text: a parse finds
them.

## What this means (judgement)

- Everything the owner asked to capture (answers, notes, reactions, annotations, review verdicts,
  attachment metadata) is already written by Plannotator, as a sequenced event log. No wrapper
  is needed to see it.
- The log is internal and undocumented. Only `export-decisions v1` and the MCP read are
  documented. Reading the files directly ties the tool to a format that can change in any
  release; the `v` field gives a check.
- A comment on message text arrives in the reply body as text ("Feedback on your message"); its
  anchor is not in a field seen here.
