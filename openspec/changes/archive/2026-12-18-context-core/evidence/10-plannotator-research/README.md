# Plannotator research: how idea-to-code can read the Inbox without a wrapper

Run `ledger-system`, side step 10. Source: GitHub backnotprop/plannotator, shallow clone in `src/` (package version 0.29.29, commit af31837, 2026-12-11; installed CLI 0.29.29). Paths below are relative to `src/`. Evidence: source, run (read-only, here), docs (`--help`, `docs/agent-guides/`). I read field names and counts on disk, not message text.

## Short answer

Plannotator already has the feed we want, in two forms, neither documented as a public contract: the append-only JSONL store with one global `seq` counter, and a local SSE route `GET /api/inbox/events?cursor=<seq>&once=1` that replays records changed after a seq (no token needed here). Read the JSONL files as primary, use `seq` as the cursor, use `v` and the unknown-kind rule to detect format change. Never use `read_thread` for capture unless it runs as no session.

## 1. Storage

Layout, in `packages/shared/inbox/schema.ts:4-31` (data dir `<home>/.plannotator/inbox/`, set by `PLANNOTATOR_DATA_DIR`):

| File | Kind | Holds |
| --- | --- | --- |
| `projects/<key>/project.json` | `project` | project snapshots, last wins |
| `projects/<key>/messages.jsonl` | `message` | agent messages and the person's replies, notes, acks |
| `projects/<key>/questions.jsonl` | `question` | one record per question block or action item, with the answer |
| `projects/<key>/annotations.jsonl` | `annotation` | the person's comments, of three targets (below) |
| `cards`, `steps`, `pulls`, `swarm` (`.jsonl`, per project); `initiatives`, `scheduled` (`.jsonl`, global) | other kinds | Board, checklists, PRs, routines |
| `blobs/<sha256>`, `seq.json` | bytes, `{seq}` | attachments as sent; highest seq ever |

The writer is `packages/shared/inbox/store-log/jsonl-log.ts:80-98` (`appendFileSync`, one line, mode 0600). The kinds are the `KINDS` set at `schema.ts:73`, the type is `InboxLine` at `packages/core/inbox-types.ts:2892`.

**Line shape**: `{v, seq, at, kind, id, record}` (`schema.ts:32`, `parseInboxLine` `schema.ts:80-100`).
- `v`: `INBOX_RECORD_VERSION = 1` (`packages/core/inbox-types.ts:92`), commented "Every record and line carries this version. Fields are only ever added." It has never changed; every line on this machine has `v` 1 (run: 3114 message lines, 26 annotation lines).
- `seq`: one counter across the whole Inbox, all projects and kinds (`schema.ts:34`). The union of all lines ordered by seq is "the event log" (same file; `docs/agent-guides/inbox-foundation.md:198`). Recovered at start as the highest seen (`store.ts:1225`); `seq.json` keeps it across deletions (`jsonl-log.ts:204-210`).
- Each line is a **full snapshot** of one record. The last line per `id` is current; every earlier line stays (run: 3114 message lines for 1284 message ids; 3897 question lines for 780 ids; 26 annotation lines for 13 ids). Per-id history is therefore on disk.

**Rewritten or compacted?** Not in normal use. Lines are only appended. The one rewrite is a thread or project deletion (`jsonl-log.ts:115-146`): the files are rewritten without that thread's lines (temp file, rename), and `seq.json` holds the floor. A torn last line after a crash is skipped on read, and the next append starts on a fresh line (`jsonl-log.ts:82`, `197-200`). So a reader sees whole lines or none, but must skip an unparsable line and tolerate a file that shrinks.

**Promised stable?** Only in source comments, never in user docs: "Fields are only ever added; readers ignore what they do not know and skip a line that does not parse" (`schema.ts:36-37`). `docs/agent-guides/inbox-foundation.md:150-155` describes the layout for maintainers; no README or `--help` calls the files an interface. The engine has changed once (SQLite in 0.28.63 and 0.28.64, then back to JSONL, foundation.md:151). The core package (`packages/core`, version 0.25.44) exports the types as `./inbox-types`, but its version is not the app's.

### Record contents that matter to the ledger

- **Agent message** (`InboxMessage`, `inbox-types.ts:680`): `id`, `thread_id`, `reply_to`, `author{kind,host,session,name}`, `subject`, `body` (Markdown as sent), `created_at`, `attachments[]`, `inline_images[]`, `guide` (guided review), `thread_name`, `idempotency_key`.
- **The person's reply**: a message with `author.kind: "person"`. `body` is the text the agent read, including the sections "Answers to your questions" and "Feedback on your message from <time> (<id>)" (`packages/inbox/attachments.ts:806-811`). `own_words` is the person's own typing. Other fields: `review_verdict {of, verdict: approved|changes_requested, comments}` (`core/inbox-review.ts:209`), `attachment_verdict {attachment_id, sha256, verdict, comments}` (`inbox-review.ts:241`), `review_comments_of[]`, `quote {of, words?}` (`inbox-types.ts:4252`), `skill_reaction` (`:1187`), `to`, `sent_from`, `ack_of`, `ack_reaction`.
- **Reaction (thumbs up or any emoji)**: not its own record. It is `ack` on the agent message that was reacted to (`InboxAck`, `inbox-types.ts:1391`): `label`, `at`, `reaction {emoji,label}`, `standalone`, `settled_seq`/`settled_at` (set once the Undo window passes), `note_id`, `not_sent`, `seen_at`. A settled reaction also writes a person note with `ack_of`. Undo can drop it before settling, so `settled_seq != null` and `not_sent == null` means the agent got it.
- **Question and answer** (`InboxQuestionRecord`, `inbox-types.ts:1999`): `id` `<message id>/<key>`, `prompt`, `parsed{choices,recommendation,...}`, `answer`, `picked_at`, `sent_reply_id`, `revision`/`sent_revision`, `superseded_by`, `action_result`. A pick that is saved but not sent (`sent_reply_id` null) is a draft, not a decision.
- **Annotation** (`InboxAnnotationRecord`, `core/inbox-attachments.ts:270-300`): `id`, `message_id`, `thread_id`, `attachment_id`, `path`, `version`, `annotation` (opaque viewer object), `created_at`, `updated_at`, `removed_at`, `sent_reply_id`. The target is chosen by which optional field is set:
  - On an attachment file: `attachment_id` + `path` + `version` ("current" or the sent blob sha256); the `annotation` carries `text`, `originalText`, `blockId`, `startOffset`/`endOffset`, `startMeta`/`endMeta`, `type`, `isQuickLabel`.
  - **Comment on message text**: `message: {at}` set, `attachment_id` empty, `path` = the message id (`inbox-attachments.ts:240-248, 285-290`). The anchor is inside `annotation`: `originalText` (the exact selected words), `blockId`, `startOffset`/`endOffset`, `startMeta`/`endMeta`, and `text` is the comment. There is no separate anchor field.
  - Guided review diff comment: `guide {title, file, side, line_start, line_end, scope?}` (`inbox-attachments.ts:196-206`); `annotation` carries `filePath`, `lineStart`, `lineEnd`, `side`, `selectedText`.
  - Live site comment: `live {site_id, url, page_url}`.
  - A comment is `removed_at` set when deleted, and `sent_reply_id` set when it rode a Send. Capture on `sent_reply_id != null` and `removed_at == null`, else a draft is recorded.

Observed field names: `schema-notes.md`.

## 2. Ways out

| Surface | Source | What it gives | Leaves out / cost |
| --- | --- | --- | --- |
| JSONL files | `schema.ts` | everything, full history | undocumented as an interface; single-writer, safe to read while appended (torn last line) |
| SSE `GET /api/inbox/events?cursor=N[&once=1]` | `packages/server/inbox.ts:5022-5075`, route at `8624-8631`, payloads `4979-5015` | per changed record `{seq,kind,id,...}`; `hello` event gives current `cursor`; resumes with `Last-Event-ID` | replays only the **latest snapshot** of each record after the cursor (`store.changesSince`, `store.ts:1511`), so intermediate states are lost; message events carry only the subject, not the body (`:4989`); a deletion re-reads and is not announced |
| MCP/CLI `read_thread` | help text; `inbox-mcp.ts:1644-1700`, `inbox-mcp-read.ts:806, 1018` | `format: "full"` returns every message as its record, "for scripts"; `after: <cursor>` returns only what is new | marks things read (section 3); reply text only, not annotation records |
| `search` | help text | read-only word search | snippets only |
| `inbox export-decisions --thread <id> [--format md|html] [--out f] [--pr ref]` | `apps/hook/server/inbox-export-decisions-command.ts:21-50` | decisions with state, as the `plannotator.decisions` v1 shape (`core/inbox-decisions.ts:33,99`, `v: 1`) | per thread; questions only; action items, attachments, local paths, localhost links, session ids left out (inbox-messages.md:151). The server route also accepts `format=json` (`packages/server/inbox-decision-export.ts:111-118`); the CLI does not (`md|html` only), but the JSON sits inside the HTML in `<script id="plannotator-decisions">` |
| `plannotator inbox call <action> <json>` | `apps/hook/server/inbox-call-command.ts:292` | the MCP tools from a shell; stdout one JSON value, exit codes documented (foundation.md:28) | sets the peek flag only for thread/message reads with no session |
| HTTP `/mcp` and `/api/inbox/*` | `inbox.ts:7565-7625` | window routes, no token on loopback, cross-origin refused; `/api/inbox/bridge/*` and `/control/*` need the bearer token in `inbox.json` | window routes are internal and change freely |
| Hooks and plugin events | `apps/hook/hooks/hooks.json` | only `PreToolUse(EnterPlanMode)`, `PermissionRequest(ExitPlanMode)`, `SessionStart(compact)` | nothing fires on a reply, reaction or annotation. The reply reaches Claude Code through the plugin's own poll and `$.prompt.submit` (section 3), not a hook |
| `--notes <ids>` | `inbox-command.ts:589` | not an export: writes the Inbox note into agent instruction files | irrelevant |

No webhook, subscribe feature or `inbox export` command exists (`export` appears only in a help-routing list, `cli.ts:1412`). The websockets are the live-site proxy and Rex, not records. Run: `curl '<loopback>/api/inbox/events?once=1&cursor=8380'` returned `hello` and 14 `record` events.

## 3. How a reply reaches a Claude Code session

The Plannotator plugin's mod (`apps/hook/hooks/mod/inbox.ts`) polls the Inbox (`INBOX_BRIDGE_POLL_PATH = /api/inbox/bridge/poll`, `packages/shared/inbox/connection.ts:281`, token-guarded), claims a command, and starts a turn with `host.submit(wake)` (`mod/inbox.ts:2547`, `register.ts:315` -> `$.prompt.submit`) or appends a row into a running turn for Send now (`:2523`). The wake text (`Plannotator Inbox: <subject> (<id>)` plus the reply) is built in `connection.ts`; if a turn runs, the claim is given back until idle (`:2503-2509`). `UserPromptSubmit` therefore sees the reply only as a prompt.

A reader can see the reply **before and without** the agent: the JSONL line is written when the person presses Send, before the poll. `agent_checked_seq`/`agent_checked_at`/`read_by_agent`/`delivery` on the thread root and reply say whether and when an agent read or got it, so capture can record "answered at X, delivered at Y".

Side effects of reading (source `inbox-mcp.ts:1644-1700`):
- `read_thread` as a session: `markAgentChecked`, `settleReadPast`, `markAcksSeen`, `recordOwnRead`, `noteSessionRead`. They clear "Sent" in the person's window, stamp `seen_at` on acks, and can leave no wake to deliver (`recordOwnRead`).
- No-session reads are safe: `plannotator inbox call read_thread` with no session sets `INBOX_PEEK_META_KEY` (`inbox-call-command.ts:292`), so `callerPeeks` makes the reader a "guest" and settles nothing (`inbox-mcp.ts:478-489, 1655-1658`). `search` writes nothing.
- Reading the JSONL files or the SSE route has no effect at all.

## 4. Artifacts

- Attachment record on the message (`InboxAttachment`, `inbox-attachments.ts:86`): `id`, `path` (realpath at send time), `name`, `kind`, `sent_sha256`, `size`, `sent_at`, `media_type`, `needs_approval`. Bytes are copied to `blobs/<sha256>`, so the sent version is recoverable; `.env` files are refused.
- Inline images referenced in the body: `inline_images[]`, an attachment record plus `ref` (the src as written), captured at send or on first open (`captured: "on_open"`) (`inbox-attachments.ts:145-160`).
- Guided review: message field `guide` (`InboxGuideRef`, `inbox-types.ts:1850`), `guide_viewed[]` (files ticked Viewed), `guide_reviewed[]` (section ticks), and the comments as annotation records with file and line range. Verdict: `review_verdict` on the person's reply.
- Links: no general record of URLs in a body. Only `live_sites[]` (loopback `Prototype:` URLs, `opened_by`, `opened_at`), `parsed.shows` on questions, and PR couplings in `pulls.jsonl` (`owner/repo#N`). A URL in `body` is only in the text.

## 5. Smallest upstream change, and how to contribute

Smallest useful change: document the JSONL files as a stable interface (promote what `schema.ts:1-38` already says into `docs/agent-guides/inbox-foundation.md`), plus a CLI command over `store.changesSince` or the files:

`plannotator inbox export --since <seq> [--project <path>] [--format jsonl]`

printing `InboxLine`s ordered by seq and a trailing `{"cursor": N}`. The reader exists (`jsonl-log.ts read()`) and the CLI has the pattern (`inbox-export-decisions-command.ts`). Smaller still: say in the docs that the SSE `once=1` route is supported. Contribution process: `CONTRIBUTING.md` says fork, change, pull request; dual licence Apache-2.0 or MIT, contributions under the same terms. The file requires no issue first, but the project works from design briefs (`.product/approved/`), so an issue first is wise. I contacted no one.

## 6. Recommendation for idea-to-code

- **Surface**: read `<home>/.plannotator/inbox/projects/<key>/*.jsonl` directly (path from `PLANNOTATOR_DATA_DIR`, else the home default; project key from `project.json` matched on `root`). Only it has annotations as records, per-id history, acks, verdicts and drafts, with zero side effects. Fallback for anything the lines lack: `plannotator inbox call read_thread` with `format: full`, run with **no session** (peek, settles nothing).
- **Position**: keep one cursor per Inbox: `max(seq)` consumed. Each run: read all files of the projects in the run, keep lines with `seq > cursor`, sort by seq, write ledger entries, store the new cursor. Dedupe on `(kind, id, seq)`. Because snapshots repeat, derive events by diffing a record's new line against the previous snapshot (new `answer`, `ack.settled_seq`, `sent_reply_id`, `removed_at`, `review_verdict`), not by line. Keep `seq.json`'s value beside it. If a file is smaller than last time or `seq.json` decreased below the cursor, a deletion or reset happened: re-read from 0 and mark a gap.
- **Detect format change**: record `v` per line and the Plannotator version (`inbox.json` `version`, plus `plannotator --version`); a line with `v` != 1, a kind not in the known set, or a known record missing a field we rely on is a **format break**: stop writing derived entries, keep raw lines, and tell the owner. Unknown additive fields are ignored by design. Keep a fixture of lines per kind in our tests.
- **Trigger**: no event hook exists, so run the pull from our own hooks (`UserPromptSubmit`, `Stop`, as in the earlier note); the SSE `once=1` call is a cheap "changed?" probe.
- **Plannotator not installed**: `<home>/.plannotator/inbox` absent and `plannotator` not on PATH: the capture is off, the ledger records "no Inbox" once per run, nothing fails. If installed but the Inbox never started: no files; same. If files are there but the CLI is missing, the file read still works.
- **Upstream**: ask later for a documented `export --since`; until then the files are "documented in source comments, not promised".

## Checks

Clone in `src/`; read-only reads of `<home>/.plannotator/inbox/projects/*/` (names, counts, `v`, seq 2 to 8405); one loopback SSE call. Earlier note: run-ladder `04-capture-mechanisms/README.md`.
