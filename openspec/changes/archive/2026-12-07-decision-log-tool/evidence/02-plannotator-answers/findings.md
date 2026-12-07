## Plannotator questions and answers: findings (read-only)

Versions: CLI `plannotator 0.29.17` (`<home>/.local/bin/plannotator`, ELF binary). Plugin cache holds only 0.28.30 and 0.28.32 (`<home>/.claude/plugins/cache/plannotator/plannotator/`), so plugin source is one minor version behind the CLI. Inferences are marked.

### 1. Question block syntax (`plannotator inbox --help`, saved as `evidence/02-plannotator-answers/inbox-help-full.txt` lines 210-245, 285-308)
- `:::question` (one choice), `:::question-multi`, `:::question-text`. A block with no choices is free text.
- Line 1 is the prompt. Later lines before choices are context. Choices: `- [ ] label` or `- [ ] label - why`.
- `Recommended: <label>` marks the recommendation. `- [x]` marks a settled choice.
- Optional lines: `Stakes:`, `Why:`, `Reversible: no - <why>`, `Shows: ![alt](path)`.
- `Stopped:` and `Holds up:` keys exist (help lines 9-20).

### 2. Question and answer data model
- Key format (binary, `questionKey`): `q-` + FNV-1a 32-bit hex of `` `${kind}.${normalizeQuestionText(prompt)}` `` (8 hex chars). An optional `-N` suffix is allowed by regex `^q-[0-9a-f]{8}(?:-\d{1,3})?$`. Actions use `a-` + hash8 of `action.<prompt>` (`inboxActionKey`). `normalizeQuestionText` was not located (inferred: whitespace and markdown normalization). Consequence (inferred): rewording a prompt changes its key.
- Message ids: `msg_` + 26 Crockford base32 chars (ULID-like, from the ID_TOKEN regex in the binary).
- Addressing: `<message id>/<key>` (help, send_message `supersedes`, `done`).
- read_thread (`format: "full"`) shows a question as: `key`, `kind` (single, text, action), `prompt`, `choices`, `context`, `recommendation`, `state`, `answer`, `picked_at`, `picked_by`, `sent_reply_id`, `sent_revision`, `revision`, `position`, `stopped`, `holds_up`, `superseded_by`, `orphaned`, `set_aside_at`, `suggested_text`, `asked_by_agent_id`. Verified on one real thread: 8 questions, all `state: sent`, all `key` starting `q-`.
- Answer object: `{key, kind, prompt, selected: [list], sourceLine: int, note?, other?, text?, v}`. `answer.key` equals the question key (checked on 198 stored answers).
- States (binary, `inboxQuestionState`, partly read): `superseded`, `answered_in_reply`, `closed` (action done by agent, thread resolved, or set aside), action states `open`/`picked`/`sent`, question `open` when `answer === null`. The rest of the function was not read (inferred).
- Reply text carries `## Answers to your questions` (binary, 12 hits). Answers arrive as the person's reply message; the reply id is `msg_…`.

### 3. Reading answers
- `read_thread` (CLI call or MCP tool): by `thread_id` or `message_id`. No lookup by question key alone. An agent needs the message id or thread id, then finds `questions[].key`. `search` covers words only.
- `plannotator inbox call read_thread '<json>'` prints one JSON value on stdout. Exit codes: 0 ok, 1 refused or no Inbox, 2 bad usage (help, "Scripting the Inbox").
- `read_thread` without an id lists threads with `questions: {open, picked, prompt}`, `unread`, `last_person_at`.
- Storage (file names and key shapes only, `<home>/.plannotator/inbox/`): not SQLite. Per-project append-only JSONL: `projects/<slug>/{questions,messages,cards,pulls}.jsonl`, `project.json`. Each line is `{at, id, kind, record, seq, v}`. Kinds seen: `question` (289 events), `message` (208), `card` (114), `thread_pull` (28). Also `inbox.json`, `seq.json`, `blobs/`, `tags.json`, `board.json`. Four projects, including `idea-to-code-5a98ae`.
- Plan archive: `<home>/.plannotator/plans/` (3 files, names only: `<slug>-<YYYY-MM-DD>-approved.md`). Binary `saveFinalSnapshot` and `parseArchiveFilename` show `<slug>-<approved|denied>.md` holds the plan text, then `---`, then annotations, plus `.annotations.md`. This is ExitPlanMode plan review, not Inbox questions.

### 4. Hooks and events
- No hook or event fires when an answer arrives in the CLI.
- Claude Code plugin path (plugin `hooks/mod/inbox.ts` lines 1-45): a 1 s long poll (`POST /api/inbox/bridge/poll`) delivers the reply as a new turn once the session is idle. The wake starts `Plannotator Inbox: <subject> (<reply id>)`. Send-now delivers mid-turn. A `state` event reports turn start and end.
- `wait_for_reply` (`hooks/mod/inbox-default-tools.ts:196`): long-polls about 50 s with a cursor. The string appears 11 times in the 0.29.17 binary but not in `inbox --help` (inferred: the tool exists, help omits it).
- Non-Claude-Code MCP clients: no wake. The reply waits until `read_thread` (help, "Where replies go"). Codex, Qwen, T3 and Antigravity get one wake.
- Compaction hook (`hooks/hooks.json`) prints a reminder only.

### 5. Ways an outside tool could read answers
- CLI with JSON: `plannotator inbox call read_thread '{"thread_id":"msg_…","format":"full"}'`, parsed with jq or Python. `plannotator inbox call search` finds words. `plannotator inbox status --json` gives the running state.
- Files: tail `<home>/.plannotator/inbox/projects/<slug>/questions.jsonl`, which holds the `answer` and `sent_reply_id` fields (read-only, no lock contract documented; inferred, format is internal and unversioned beyond `v`).
- Decision export: `plannotator inbox export-decisions --thread <id> --format md` (stdout or `--out`). Output starts `<!-- plannotator-decisions v1 thread=… -->`, then a table of Q, Answer, Recommendation, then `### D<n>.` sections, `<sub>Asked by … answered …</sub>`. `--pr <ref>` writes into a PR and updates it in place. The export is a rendered view of answers, not a ledger format.

### 6. What a tool could write
- `plannotator inbox call send_message '{"body": "...:::question block...", "thread": "...", "idempotency_key": "..."}'`. Returns `message_id`, `thread_id`, `cursor`, `url`, and `actions`. `idempotency_key` makes reruns safe. Refused payloads exit 1.
- Ledger closure: `supersedes: ["<msg>/<key>"]` closes a stale question. `answered_in_reply: [{question, quote}]` records an answer given in chat.
- A ledger entry can be sent as a question block with `Recommended:` and `Why:` lines. Keep `prompt` stable: the key is hash-derived, so rewording makes a new key (inferred from `questionKey`).
- Turning the Inbox on needs the person (`plannotator inbox on`, "Never run … unless the person asks", help lines 40-50). Sends write to the person's Inbox and are visible to them.

### 7. Limits
- Keys depend on the prompt text, so ledger-to-key mapping must store the key returned by `send_message` (`actions`, `cursor`, read_thread), not recompute it.
- A question's answer is only reachable through its thread. Answers in chat are not tracked unless the agent records `answered_in_reply`.
- The person may answer "Other", a note, or skip (`Skipped`). A skip does not show as an answer; the tool must treat `Skipped` as no decision.
- `answer.selected` is a list; `text` questions have their own `text` field.
- Internal JSONL and binary-derived logic are unversioned (`v` only), and the plugin is 0.28.x while the CLI is 0.29.17. Re-verify field names after upgrades.
- Saved raw outputs in the evidence folder contain the user's Inbox text: `export-sample.md` and `rt-full.json`. Do not share them.
- Side effect: one stderr redirect briefly wrote `/tmp/x`; it was removed.

Evidence folder: `<home>/dev/idea-to-code/.i2c/runs/decision-log-tool/evidence/02-plannotator-answers/` (`inbox-help-full.txt`, `export-decisions-help.txt`, `archive-help.txt`, `binary-strings.txt`, `export-sample.md`, `rt-full.json`).Raw command output of this side step is not kept in the repo: it held local paths and private data.
