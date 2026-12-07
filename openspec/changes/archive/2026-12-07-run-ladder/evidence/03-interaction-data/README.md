# Plannotator interactions as data (plannotator 0.29.21)

Question: for each kind of interaction the owner can make in Plannotator, what does it look like as data, where can a tool read it, and which ids tie it to the message, question, file and line it is about?

## Answer

Every interaction reaches the agent as **one message written by the person** (a reply, or a short note that the Inbox writes in the person's name). That message exists in three places with three levels of detail. The **wake text** is prose only: it carries the reply id and the thread id, and names a question by number (`Q3`), not by key. **`read_thread` with `format: "full"`** gives structure for question answers, action items, reactions, verdicts, tags and thread starts, but gives comments on message text, annotations on files and the words of the reply box only as Markdown text inside the reply's `body`. **The Inbox store on disk** is the only place that holds every interaction as a record with ids: `questions.jsonl` (answers and action items, each change as a line), `annotations.jsonl` (comments on messages, files, guided reviews and running apps, each with the id of the reply that carried it) and `messages.jsonl` (replies, reactions, verdicts, tags). Two things have no structured form anywhere: the words typed in the reply box (they sit inside `body`, between generated lines), and the line number of a file annotation (it is only in the text). Reading with `read_thread` is not free of side effects: it marks the person's replies as read by an agent. The store format is internal and has no documented contract.

## Sources

| Mark | Source | How it was read |
| --- | --- | --- |
| G | `plannotator inbox --help` (642 lines), `--help before-after`, `export-decisions --help` | read in parts; section names are cited |
| T | `read_thread` with `format: "full"` on the example thread `msg_01M97S3XJNWTKG8RX3X09SMB79` (12 messages, 18 questions) | saved to a scratch file, inspected with scripts; field paths are cited |
| S | The Inbox store, `<home>/.plannotator/inbox/` | read-only scripts that print key names, types and enum values; no text of other projects |
| W | Claude Code transcripts, `<home>/.claude/projects/*/*.jsonl` | a script found 158 wake records and printed at most 600 characters of one example per kind |
| B | The `plannotator` 0.29.21 binary, which holds its own JavaScript source as text | searched with a script; function names are cited. An addition to the sources asked for |
| P | The Claude Code plugin source, 0.28.32, `hooks/mod/inbox-contract.ts` in the plugin cache | read directly |
| E | `plannotator inbox export-decisions` run on the example thread (md and html) | output saved to scratch, shape inspected |
| N | The earlier note, `openspec/changes/decision-log-tool/evidence/02-plannotator-answers/findings.md` (0.29.17) | compared field by field |

Evidence words used below: **seen** means observed in T, S or W. **guide** means stated in G and not observed. **source** means read in B or P and not observed. `not settled` means no source settles it.

Raw dumps are not kept in the repo. They hold local paths and private text.

## How a reply is put together

This explains the table.

1. The person presses Send. The window calls `sendReply(messageId, input)`. The input has `words` (the reply box), `questions` (answers), `skip`, `actions`, `annotation_ids`, `feedback` (Markdown that the window itself composed from the annotations), `review_verdict`, `attachments` and `tags` [B: `sendReply`].
2. The server writes **one** message record with `author.kind: "person"` and `reply_to`. Its `body` is: a generated first line, the words, the `## Answers to your questions` section, the `## Action items you asked for` section, then the `feedback` text [B: `sendReply`, `composeInboxReplyBody`; seen in T: `thread.messages[4].body`].
3. In the same step the server marks each answered question (`sent_revision`, `sent_reply_id`) and each sent annotation (`sent_reply_id`) [B: `sendReply`; seen in S].
4. The wake is that `body`, wrapped. The Claude Code plugin adds the first line `Plannotator Inbox: <title> (<reply id>)`, one instruction line for the kind of wake, and a closing line with the thread id [P: `inboxWakeText`; seen in W]. The server can add lines after the body: `Attached: <name> (<path>)`, `(They sent this from another device …)`, the checklist line, the line about changed pull requests [B: `inboxAttachedLines`, `inboxSentFromLine`, `inboxStepsWakeLine`, `inboxPullsWakeLine`; the first two seen in W].
5. In the transcript the wake is a record with `type: "user"`, `origin: {kind: "plugin", name: "plannotator"}` and `pluginPrompt: {name, text}`. Its `message.content` starts with the line `The plannotator plugin sent a message:` and ends with a line that Claude Code adds [seen in W].

The plugin is 0.28.32 and the Inbox is 0.29.21. So the wrapping lines come from an older version than the body. Example: the guide gives the closing line as `[for context: read_thread (opt: set limit) or search · help: plannotator inbox --help]` [G: "Where replies go"; B: `INBOX_WAKE_CLOSING_LINE`], but every wake in the transcripts ends with `[thread <thread id> · more: mcp__plannotator__plannotator_inbox read_thread · how it works: plannotator inbox --help]` [seen in W; P: `inboxWakeClosingLine`].

## The table

Field paths under "read_thread full" start at `thread.messages[]`. Store paths start at `record` of a JSONL line `{v, seq, at, kind, id, record}` in `<home>/.plannotator/inbox/projects/<project slug>/`.

| Kind of interaction | Wake text | `read_thread` full | Store | Ids that anchor it | Caveats |
| --- | --- | --- | --- | --- | --- |
| 1a. Picked choice (one choice) | Under `## Answers to your questions`: `### Q<n>. <prompt> (line <N>)`, then `Answer: <label>`. ` (your recommendation)` is added when the pick is the agent's. **seen** [W; G: "Asking the reviewer questions"] | On the **asking** message: `questions[].answer {v, key, kind: "single", prompt, selected: [<label>], sourceLine}`, `state: "sent"`, `picked_at`, `picked_by {id: "person", name: null}`, `sent_reply_id`, `revision`, `sent_revision`, `message_id`, `position`. The reply holds the same as text in `body`. **seen** [T: `messages[2].questions[0]`] | `questions.jsonl`, kind `question`, line `id` = `<message id>/<key>`. `record.answer` has the same shape. One line per change. **seen** [S] | Thread id. Asking message id. Key `q-<8 hex>`. Reply id (`sent_reply_id`). In the wake: only the reply id, the thread id, `Q<n>` (= `position` + 1) and the line (= `sourceLine`) [B: `inboxQuestionLabel`; T: `sourceLine: 36` against `(line 36)`] | The wake has no key. With answers on one message it does not name the asking message either: look up the reply's `reply_to`. Two times exist: `picked_at` (the click) and the reply's `created_at` (Send) |
| 1b. Picked choice with a note | As 1a, plus a line `Note: <words>`. **seen** [W] | As 1a, plus `answer.note`. **seen** [T: `messages[2].questions[2].answer.note`] | As 1a. The note is saved while it is typed: one question has 20 lines, the asked line, then `revision` 1 to 18 with `sent_revision: 0`, then the sent line. **seen** [S] | As 1a | A reader of the store must take only lines with `sent_revision == revision` and a `sent_reply_id`. The other lines are drafts |
| 1c. Picked choices (several) | `Answer:` or `Answer (your recommendation):`, then one `- <label>` line per choice, then `Note:`. **seen**, form only, in another thread [W] | `answer.kind: "multi"`, `answer.selected: [<label>, <label>]`. **inferred**: one function builds every question for `read_thread` [B: `toInboxQuestion`]. Not in the example thread | `record.kind: "multi"`, `record.answer.selected` with two entries. **seen** [S: 2 questions] | As 1a | Not in the example thread |
| 2. "Other" with words | `Answer: Other: <words>`. **seen** [W] | `answer.selected: []`, `answer.other: "<words>"`. **seen** [T: `messages[2].questions[3].answer`] | Same keys. **seen** [S: 34 lines with `answer.other`] | As 1a | The words replace the choice: `selected` is empty |
| 3. Free-text answer | `Answer:` on its own line, then `> <words>`. **seen** [W] | `kind: "text"`, `answer.kind: "text"`, `answer.selected: []`, `answer.text: "<words>"`. **seen** [T: `messages[5].questions[4].answer`] | Same keys. **seen** [S] | As 1a | A choice question that is answered with words uses `other`, not `text` |
| 4. Skipped question | The line `Skipped` under the heading. The first line of the reply counts it: `Answered 7 questions, skipped 1.` **seen** [W]. "Skip them" in the reply box reads `Skipped by the person`. **guide** [G: "Where replies go"] | `answer.selected: []`, `answer.skipped: true`, `state: "sent"`. **seen** [T: `messages[2].questions[5].answer`]. `answer.by_reply: true` for "Skip them". **source** [B: `inboxSkipAnswer`] | Same keys. **seen** [S: 7 lines with `answer.skipped`] | As 1a | A skip is an answer object and the state is `sent`. Test `skipped` before reading `selected` |
| 5. Words in the reply box | The text after the generated first line and before `## Answers to your questions`. The whole body when the reply answers nothing. **seen** [W] | The person's message: `body` (no field of its own for the words), `reply_to`, `created_at`, `idempotency_key`, `delivery {state, host, session, at}`, `to` when it is addressed to one session. **seen** [T: `messages[4]`, `messages[10]`] | `messages.jsonl`, kind `message`. The same keys, plus `sent_from {kind: "here" or "tailnet"}`. **seen** [S] | Reply id. `reply_to`. Thread id | No place separates typed words from generated text. Parse by position. Files pasted into the reply: `Attached: <name> (<path>)` in the wake, `attachments[]` on the person's message, the file under `uploads/<attachment id>/`. **seen** [W, S] |
| 6. Comment on selected text of a message | `# Feedback on your messages`, an intro line, `## Feedback on your message from <local time> (<message id>)`, `### 1. Feedback on: "<selected words>"`, `In question 8: "<prompt>"` when the words are inside a card, `> <comment>`, `---`. **seen** [W] | **Only as that text** in the reply's `body`. The commented message has no field for it. **seen** [T: `messages[4].body`; `messages[2]` has no such key] | `annotations.jsonl`, kind `annotation`: `{id, thread_id, message_id, attachment_id: "", path: <message id>, version: "current", message {at}, annotation {id, blockId, startOffset, endOffset, type: "COMMENT", text, originalText, createdA, author, startMeta, endMeta}, created_at, updated_at, removed_at, sent_reply_id}`. **seen** [S] | Annotation id (a UUID). `message_id` of the commented message. `sent_reply_id`. `annotation.blockId` and offsets. `annotation.originalText` (the selected words) | The structured record is only in the store. `blockId` and the offsets are positions in the rendered page, not in the Markdown source. The store has two lines per comment: saved, then sent |
| 7. Annotation on an attached file | `# Feedback on the attached files`, an intro line, `## <path of the file>`, `### 1. (line 29) Feedback on: "<selected words>"`, `> <comment>`. **seen** for Markdown [W]. A video comment starts `At 1:42 (102.4 s of 7:41)` and gives the path of the paused frame. **guide** [G: send_message, `attachments`]. Code lines and images: `not settled` | **Only as that text** in the reply's `body`. The asking message lists the file: `attachments[] {id, path, name, kind, size, sent_sha256, sent_at, sent_mtime}`. **seen** [T: `messages[2].attachments[0]`] | `annotations.jsonl`, kind `annotation`: as row 6, with `attachment_id: "att_…"`, `path: <file path>`, `version: "current"` or the sent sha256, and no `message` key. **seen** for Markdown [S]. Video: `annotation.blockId: "video"`, `annotation.inboxVideo.time` in seconds. **source** [B: `saveAnnotation`] | Annotation id. `attachment_id`. `message_id` of the message that attached the file. `path` and `version`. `sent_reply_id` | **The line number is only in the text.** The window sends it as `annotation.exportLocation` and the store drops that key [B: `withoutExportLocation`]. `version: "current"` means the file as it was on disk, which can differ from the sent version |
| 8. Emoji reaction on a message | `Plannotator Inbox: <subject> (<note id>)`, then `The person marked your message <thumbs-up emoji> Looks good (<message id>). No reply needed unless you have a question.`, then `[thread <thread id>]`. **seen** [W; P: `inboxAckLine`]. It arrives about ten seconds later [G: "Where replies go"] | On the reacted message: `ack {label, at, reaction {emoji, label}}`, only once the undo time has passed. **guide** and **source** [G: read_thread; B: `agentThread`]. Not in the example thread | `messages.jsonl`. On the agent's message: `ack {label, at, read_seq, made_read, settled_seq, settled_at, seen_at, note_id, not_sent}`, plus `reaction {emoji, label}` for another emoji [B: `ackMessage`]. A note message: `author.kind: "person"`, `reply_to`, `ack_of: <message id>`, `idempotency_key: null`, body `The person reacted <emoji> <label> to your message (<message id>). Take it as a go.` **seen** [S: 17 `ack` lines, all `label: "Looks good"`] | Reacted message id (`ack_of`). Note id (`ack.note_id`). Thread id | The plugin (0.28.32) words every reaction as thumbs-up "Looks good": another emoji is lost in the wake (**inferred** from P). `ack.not_sent: "replied"` means no note was sent because the person replied first. **seen** [S] |
| 9. Verdict of a guided review | The words of the reply start `I approved your review "<title>".` **seen** [W]. With comments: `…, with 2 comments below. Nothing in it blocks the change.` Asking for changes: `I reviewed "<title>" and I am asking for changes: my 2 comments are below.` The comments follow under `# Feedback on the guided review`. **source** [B] | On the person's reply: `review_verdict {of, verdict, comments}`. On the review message: `guide {title, …}`. **inferred**: `wire` passes stored keys through [B]; the guide names `guide.title` [G: read_thread]. Not in the example thread | `messages.jsonl`: reply `review_verdict {of: <review message id>, verdict: "approved" or "changes_requested", comments: <count>}`, `review_comments_of`. Review message: `guide {title, sha256, review, files, sections, chapters, additions, deletions, source}`, `guide_reviewed [bool]`. **seen** [S: one verdict, `approved`, `comments: 0`]. Line comments: `annotations.jsonl` with `guide {title, file, side, line_start, line_end, scope}`, `path: <file>`, `version: <guide sha256>`, `annotation {filePath, lineStart, lineEnd, side, type, text}`. **source** [B: `saveGuideAnnotation`] | Review message id (`review_verdict.of`). Reply id. For a line comment: file, side (`old` or `new`), first and last line, guide sha256 | Review line comments are the one annotation kind that keeps line numbers in the store. Not observed with comments |
| 10. Action item marked Done, Can't do it or Skip | First line `Did 1 action item.` Then `## Action items you asked for`, `1 of 1 done.`, `### A1. <what to do>`, `Done, 9:06 AM.` **seen** [W]. `Can't do it: <reason>`, `Skipped by the person, <time>.`, `Note: …`. **guide** [G: "Where replies go"] | On the asking message: `questions[]` with `kind: "action"`, `key: "a-…"`, `answer: null`, `action {where, where_url, run, watching}`, `action_result {outcome, note, at, by, staged}`, `state`. **source** [B: `toInboxQuestion`]. Not in the example thread | `questions.jsonl`, `record.kind: "action"`, `id` = `<message id>/a-<8 hex>`, `action_result {outcome: "done", "cant" or "skip", note, at, by: "person" or "agent", staged}`, `picked_at`, `picked_by`, `sent_reply_id`. **seen** [S: 32 lines, outcomes `done` and `cant`]. `skip`: **source** [B] | `<message id>/a-<key>`. Reply id. In the wake: `A<n>` (= `position` + 1) | `answer` stays null: the result is in `action_result`. `by: "agent"` means the agent saw it done (send_message `done`), not the person |
| 11a. A thread the owner starts | First line, then `The person started a new thread with you in the Plannotator Inbox: …`, then their words. With Board tracking on, a `<plannotator-board-request>` block follows. **seen** [W; P: `INBOX_NEW_THREAD_INSTRUCTION`] | The first message: `author.kind: "person"`, `reply_to: null`, `started_by_person: true`, `to {host, session}`, `launch {…}`, `board_request: true`, `thread_name`, `named_by {kind: "person", at}`. **seen** [T: `messages[0]`] | `messages.jsonl`, the same keys. **seen** [S] | Thread id = id of the first message | The id on the wake's first line is the thread id here, not a reply id |
| 11b. A tag of another agent | For the tagged session: `The person tagged you in a Plannotator Inbox thread that another session owns. …`, then a line that names the owner. For the owner: `This reply also tags <names> (other sessions); …`. **guide** and **source** [G: "Where replies go"; P: `INBOX_TAGGED_INSTRUCTION`] | On the person's reply: `to`, `tagged [{agent, session}]`, `tagged_you: true`. **guide** and **source** [G: read_thread; B: `agentThread`] | `messages.jsonl`: `tags [{host, session, name, label, wakes, handed_away}]`, `handoff {from, label, at}`. **source** [B: `sendReply`]. No such line in this store | Reply id. Session of each tagged agent | Not observed |
| 11c. Re-ask | Second line `The person asked, from the Plannotator Inbox, for the open questions in this thread to be asked again, …`. The body lists the open questions by id. **guide** and **source** [G; P: `inboxReaskInstruction`] | A note message by `person` with `reask: [<message id>/<key>, …]`. **inferred** [B: the wake reads `reply.reask`] | `messages.jsonl`, same key. **source**. No such line in this store | The ids in `reask` | Not observed |
| 11d. Set aside, mark read | A message that starts `Set aside for now; don't wait on these:`, then `- Q1. <prompt>` and `- A1. <prompt>` lines. **guide** and **source** [G; B: `composeInboxSetAsideBody`]. Mark read with nothing waiting: no wake (**inferred**) | Each question: `state: "closed"`, `set_aside_at`. A note message with `set_aside: [<question ids>]`. **source** [B: `toInboxQuestion`, `tellSetAside`]. In T every `set_aside_at` is null | `questions.jsonl`: `set_aside {at, read_seq, previous {…}}` and `answer` set to a skip. `messages.jsonl`: first message `person_read_seq`, `person_read_at`; the note. `acted.json`: `threads {<thread id>: <time>}`. `person_read_*` **seen** [S: 53 lines]; the rest **source** | Question ids in the note's `set_aside` list | Not observed. A set-aside question also carries `answer.skipped: true`: read `set_aside` to tell it from a skip |

## Examples (redacted)

Kind 1b, 2, 3, 4 and 5 in one wake, from the example thread [W]:

```text
Plannotator Inbox: <thread name> (msg_<reply id>)
The person replied to you in the Plannotator Inbox. Their reply follows as they wrote it: …

Answered 7 questions, skipped 1.

<the words typed in the reply box>

## Answers to your questions

7 of 8 questions answered.

### Q3. <prompt> (line 73)
Answer: <label>
Note: <note words>

### Q4. <prompt> (line 92)
Answer: Other: <words>

### Q6. <prompt> (line 136)
Skipped
```

A free-text answer, from the example thread [W]:

```text
### Q5. <prompt> (line 102)
Answer:
> <words>
```

Answers on two messages in one reply, with a multi answer. Form only, from another thread [W]. The question headings move one level down:

```text
## Answers to your questions

### Your message msg_<first asking message id>

8 of 8 questions answered.

#### Q7. <prompt> (line <N>)
Answer (your recommendation):
- <label>
- <label>

### Your message msg_<second asking message id>
```

The same picked answer in `read_thread` full [T]:

```json
{"key": "q-765f1455", "position": 2, "kind": "single", "state": "sent",
 "answer": {"v": 1, "key": "q-765f1455", "kind": "single", "prompt": "<prompt>",
            "selected": ["<label>"], "note": "<note words>", "sourceLine": 73},
 "revision": 18, "sent_revision": 18,
 "picked_by": {"id": "person", "name": null}, "picked_at": "2026-12-07T08:49:00.304Z",
 "sent_reply_id": "msg_<reply id>", "message_id": "msg_<asking message id>"}
```

The comment on message text, kind 6. In the wake and in the reply's `body` [W, T]:

```text
# Feedback on your messages

The following feedback is on the text of your messages in this thread, one section per message. …

## Feedback on your message from 9:31 AM (msg_<commented message id>)

I've reviewed this message and have 1 piece of feedback:

### 1. Feedback on: "<the selected words>"
In question 8: "<prompt of question 8>"
> Example comment 1, please don't act on this.

---
```

In the store [S: `annotations.jsonl`, the second of two lines]:

```json
{"v": 1, "seq": 2215, "at": "2026-12-07T09:18:02.770Z", "kind": "annotation", "id": "<uuid>",
 "record": {"id": "<uuid>", "project_id": "prj_…", "thread_id": "msg_<thread id>",
   "message_id": "msg_<commented message id>", "attachment_id": "", "path": "msg_<commented message id>",
   "version": "current", "message": {"at": "2026-12-07T08:31:56.890Z"},
   "annotation": {"id": "<uuid>", "blockId": "block-29", "startOffset": 994, "endOffset": 1147,
     "type": "COMMENT", "text": "Example comment 1, please don't act on this.",
     "originalText": "<the selected words>", "createdA": 1796634511510, "author": "<generated name>",
     "startMeta": {"parentTagName": "SPAN", "parentIndex": 274, "textOffset": 4},
     "endMeta": {"parentTagName": "P", "parentIndex": 47, "textOffset": 157}},
   "created_at": "2026-12-07T09:08:31.518Z", "updated_at": "2026-12-07T09:18:02.770Z",
   "removed_at": null, "sent_reply_id": "msg_<reply id>"}}
```

An annotation on an attached Markdown file, kind 7 [W, S]:

```text
# Feedback on the attached files

The following feedback is on the files you attached, one section per file and version.

## <project>/openspec/changes/<change>/design.md

I've reviewed this document and have 1 piece of feedback:

### 1. (line 29) Feedback on: "<the selected words>"
> <comment>
```

Its store record has `attachment_id: "att_…"`, `path` = that file path, `annotation.blockId: "block-17"`, `startOffset: 1`, `endOffset: 21`, and no line number.

A reaction, kind 8, in the store [S: `messages.jsonl`], first on the agent's message, then the note:

```json
{"ack": {"label": "Looks good", "at": "<time>", "read_seq": 665, "made_read": true,
         "settled_seq": 667, "settled_at": "<time + 10 s>", "seen_at": "<time>", "note_id": "msg_<note id>"}}
{"id": "msg_<note id>", "reply_to": "msg_<reacted message id>", "author": {"kind": "person"},
 "ack_of": "msg_<reacted message id>", "idempotency_key": null,
 "body": "The person reacted <thumbs-up emoji> Looks good to your message (msg_<reacted message id>). Take it as a go."}
```

A verdict, kind 9 [S], and an action item, kind 10 [S]:

```json
{"review_verdict": {"of": "msg_<review message id>", "verdict": "approved", "comments": 0}}
{"id": "msg_<asking message id>/a-c8bf7d1f", "kind": "action", "answer": null,
 "action_result": {"outcome": "done", "note": null, "at": "<time>", "by": "person", "staged": true},
 "picked_by": {"id": "person", "name": null}, "sent_reply_id": "msg_<reply id>"}
```

## Kinds the list missed

- **Comments on the person's own messages**: section `# Feedback on my messages` [B: `INBOX_OWN_MESSAGE_FEEDBACK_TITLE`]. Not observed.
- **Comments on a running app**: section `# Feedback on your running app`. The annotation record has `live {site_id, url, page_url}` and `path` = the site URL [B: `saveLiveAnnotation`]. Not observed.
- **Comments on a pull request shown in the thread**: section `# Feedback on pull request <ref>` [B: `INBOX_PULL_FEEDBACK_TITLE_LINE`]. Not observed.
- **Comments on a prototype page of a choice**: they come back in the reply under that option's name [G: "Trade-offs and prototypes"]. Not observed.
- **A question card inside an attached file**: the question carries `attachment {id, name, …}` and its key can end in `-2`, `-3` [B: `toInboxQuestion`, `inboxFileQuestionKey`]. Not observed.
- **A command run with the Run button, and a saved secret**: the reply starts `Command you asked the person to run`; a save names the secret, never its value [G: "Commands the person runs, and secrets"]. Not observed.
- **Send now**: `deliver_now_at`, `deliver_now_by: "person"` or `"auto"`, `delivery.into_turn` on the person's message [seen in S].
- **The person changes the pull requests of a thread**: wake line `The person changed this thread's PRs: added …; removed …` [B: `inboxPullsWakeLine`]. Store: `pulls.jsonl`, kind `thread_pull`, `added_by.kind`. Only `agent` was seen [S].
- **Board**: a card moved or noted by the person, `cards.jsonl`, kind `card`, `moved_by.kind: "person"`, `heard_by.kind: "person"`, `dropped {by, reason, at}`, `notes` [seen in S, keys only]. Board tracking turned on for a thread: `board_request: true` and the `<plannotator-board-request>` block in the wake [seen in T, W].
- **A reply sent to another session, a hand-off**: `to`, `took_over`, `handoff`; wake line `This reply was written to another <agent> session that has ended. …` [B: `sendReply`; P: `inboxRedirectedLine`]. Not observed.
- **Reopen after set aside**: a note with `reopened: [<question ids>]` [B: `tellSetAside`]. Not observed.
- **A skill reaction and a nudge**: `skill_reaction {emoji, skill}` and `nudge {quiet_from}` on the person's reply. `read_thread` removes both [B: `sendReply`, `agentThread`]. Not observed.
- **Other keys on the person's reply**: `viewing` (what they looked at when they wrote), `quote`, `sketch`, `review_anchor`, `review_batch` [B: `sendReply`]. Meaning `not settled`.
- **Thread housekeeping by the person**: a name given by the person, `named_by {kind: "person"}` [seen in S, T]. Archive sets `resolved_at` [seen in S], but an agent can archive too, and who did it is `not settled`. Snooze, priority, delete: `not settled`.
- **The old Plannotator Review, outside the Inbox**: wake `Plannotator: <title> (pn-<6 hex>), Approved.` or `,  Changes requested · 1 comment.`, then `# Code Review Feedback` with the comments [seen in W]. It is not in the Inbox store. Where it is kept: `not settled`.

## What `read_thread` does not give

Only in the store:

- The record of a comment on message text and of an annotation on a file: annotation id, block and offsets, the time it was written, the id of the reply that carried it, and whether it was removed before Send [S: `annotations.jsonl`]. `read_thread` full has the text in `body` and nothing else [T].
- Every draft state of an answer: picks that were changed, notes while they were typed, a skip that was undone [S: lines with `sent_revision < revision`]. `read_thread` shows the present state only.
- A reaction before it is settled, one that was never sent (`ack.not_sent`), and whether it marked the thread read (`ack.made_read`). `read_thread` reduces `ack` to `{label, at, reaction}` [B: `agentThread`].
- Where the reply was sent from (`sent_from.kind`). `read_thread` turns it into a text line, and into nothing when it is `here` [B: `inboxFullReadLines`; T has no `sent_from`].
- `skill_reaction`, `nudge` and `supersede_skipped` [B: `agentThread`, `wire`].

Only in the wake text (and in the reply's `body`, which is the same text):

- The words of the reply box. No field holds them alone, in any of the three places.
- The line number of a file annotation, `(line 29)`.
- For a comment inside a question card, which card: `In question 8: "<prompt>"`.
- The local clock time of the commented message, `9:31 AM`. It has no date and no zone.

Only in the wake:

- The kind of wake, as its second line: a reply, a new thread, a tag, a Re-ask, a reply written to another session [P: `inboxWakeText`].
- The lines the server adds after the body, and the lines Claude Code adds around it.

Not in the wake:

- The question key, the id of the asking message (when all answers are on one message), the annotation id, the attachment id, the time of the pick.

A warning on `read_thread` itself. With `format: "full"` it calls `markAgentChecked`, `settleReadPast`, `markAcksSeen`, `recordOwnRead` and `recordAgentRead` before it answers [B: the `read_thread` handler]. So a tool that reads a thread changes what the person sees as read. Reading the store files changes nothing.

A fourth place, for answers only. `plannotator inbox export-decisions --thread <id> --format html` embeds a JSON document: `{format: "plannotator.decisions", v: 1, thread, counts, decisions[], others[]}`. Each entry has `id` (`<message id>/<key>`), `state` (`decided`, `skipped`, …), `choices[] {label, recommended, chosen}`, `recommendation {labels, text, taken}`, `answer {selected, other, text, note, skipped, sent}`, `asked {by, at, message_id}` and `answered {at, sent_at}` [E]. It holds no comment, no reply words and no reaction [E: the example comment and the reply words are absent]. Whether the export marks anything read is `not settled`.

## Stable or internal

Looks stable, because the guide names it:

- The first line of a wake, `Plannotator Inbox: <title> (<reply id>)` [G: "Where replies go"].
- The reply sections and their lines: `Answers to your questions`, `### Q<n>. <question> (line N)`, `Answer:`, `(your recommendation)`, `Other:`, `Skipped`, `Note:`, `### Your message <id>`, `Feedback on your message from <time> (<message id>)`, `Action items you asked for`, `### A1.`, `Done`, `Can't do it:`, `Skipped by the person`, `Set aside for now; don't wait on these:`, `Attached: <name> (<path>)` [G: "Where replies go", "Asking the reviewer questions"].
- The ids: `msg_…`, `<message id>/<key>`, keys that start `q-` and `a-` [G: send_message, `supersedes` and `done`].
- The fields of `read_thread` that the guide lists: `id`, `author.kind`, `created_at`, `reply_to`, `body`, `questions[]` with `key`, `state`, `answer`, `attachments[]` with `name`, `kind`, `size`, `path`, `ack` with `reaction {emoji, label}`, `guide.title`, `to`, `tagged`, `tagged_you` [G: read_thread]. One difference: the guide lists the prompt as `q`; in `format: "full"` it is `prompt` [T]. **Inferred**: the guide describes the windowed result.
- The question states `open`, `picked`, `sent`, `closed`, `superseded`, `answered_in_reply` [G: read_thread names the first four; B: `inboxQuestionState` has all six].
- `plannotator inbox call <action> <json>`: one JSON value on stdout, exit code 0, 1 or 2 [G: "Scripting the Inbox"].
- The export: the marker `<!-- plannotator-decisions v1 thread=… -->` and `format: "plannotator.decisions", v: 1` carry a version [E].

Looks internal:

- The store files. The guide names the folder and says never to edit the files; it does not describe the format [G: "Data and removal"]. A line has `v: 1` and no other version. Files seen: `messages.jsonl`, `questions.jsonl`, `annotations.jsonl`, `cards.jsonl`, `pulls.jsonl`, `steps.jsonl`, `project.json`; at the top `acted.json`, `tags.json`, `seq.json`, `board.json`, `blobs/`, `uploads/` [S].
- The `annotation` object: `blockId`, the offsets, `startMeta`, `endMeta`, `createdA`. It is the window's own object, stored as sent [B: `saveAnnotation`].
- The counters: `revision`, `sent_revision`, `seq`, `read_seq`, `settled_seq`, `person_seen_seq`, `agent_checked_seq`.
- The answer keys the guide does not name: `v`, `sourceLine`, `skipped`, `by_reply`.
- The wrapping lines of the wake. They come from the plugin and already differ from the 0.29.21 text [P, B].
- The transcript record: `origin`, `pluginPrompt`, `promptSource` are Claude Code's own fields [W].
- The feedback text is composed by the window, not by the server. The server only finds the sections again by their heading lines [B: `CARRIED_SECTIONS`, `carriesOf`].

## What a record of one interaction needs

| Part | For an answer | For a comment or annotation | For a reaction, verdict, action item |
| --- | --- | --- | --- |
| Who | `picked_by.id` (`person`) | `author.kind` of the reply (`person`) | `author.kind`; `action_result.by` |
| When | `picked_at` (the click) and the reply's `created_at` (Send) | the annotation's `created_at` and the reply's `created_at` | `ack.at`; the reply's `created_at`; `action_result.at` |
| On what | thread id, `<message id>/<key>`, the prompt | thread id, message id; for a file: attachment id, path, version; the selected words (`originalText`); the line, from the text | the message id (`ack_of`, `review_verdict.of`); `<message id>/a-<key>` |
| The words | `selected`, `other`, `text`, `note` | `annotation.text` | the emoji and label; the verdict; the outcome and note |
| The kind | pick, other, text, skip, set aside | message comment, file annotation, review comment | reaction, verdict, action result |
| Carried by | `sent_reply_id` | `sent_reply_id` | the note id or the reply id |

Two more parts make a record safe to keep:

- A key that makes a second capture harmless: the reply id with the question id, or the annotation id, or the note id.
- The source it was read from (wake, `read_thread`, store) and the Plannotator version, because the internal fields can change.

The words of the reply box need a rule of their own: the reply id, plus the text between the generated first line and the first section heading.

## What still holds from the 0.29.17 note

Holds [N against T, S, G]:

- Keys `q-` plus 8 hex characters, and `a-` for action items. Message ids `msg_` plus 26 characters. Addressing by `<message id>/<key>`.
- The answer object `{v, key, kind, prompt, selected, sourceLine}` with `note`, `other`, `text` when present, and `answer.key` equal to the question key.
- A store line is `{v, seq, at, kind, id, record}`. Answers are read by thread or message id only.
- The export marker and its Markdown table.
- The plugin cache holds 0.28.30 and 0.28.32 only.

Changed or added:

- A skip is an answer object with `skipped: true`, and the state is `sent` [T]. The earlier note said a skip does not show as an answer.
- More question fields: `message_id`, `stakes`, `why`, `reversible`, and `pros` and `cons` on a choice [T].
- More store files and kinds: `annotations.jsonl` (kind `annotation`) and `steps.jsonl` (kind `steps`) [S].
- The state function is now read in full: `superseded`, `answered_in_reply`, `closed`, `open`, `picked`, `sent` [B: `inboxQuestionState`].
- The wake's wrapping lines are the plugin's, and the plugin is a minor version behind [P, W].

## Not settled

- The wake form of a comment on a code line, on an image, and on a video moment. The guide gives the video form; none was observed.
- The `read_thread` form of a reaction, a verdict, an action item, a tag, a Re-ask and a set-aside. Each is from the guide or the source; the example thread has none.
- Whether `export-decisions` marks a thread as read.
- Where the old Review keeps its verdicts and comments.
- Whether a later Plannotator keeps the store format. Check the field names again after each update.
