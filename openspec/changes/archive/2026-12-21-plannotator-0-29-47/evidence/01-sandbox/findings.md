# Plannotator 0.29.47 against the idea-to-code tools

Installed today: 0.29.30. Checked: 0.29.47, released 2026-12-19.

**Verdict: nothing breaks in normal use.** One behaviour changed, at one place in the flow. One older bug turned up.

## How it was checked

- Both versions ran as their own Inbox, each in an isolated home folder, on a copy of this project's Inbox store. The live Inbox was never touched.
- The plugin's own tools (0.16.0) ran against both versions: `context-send ask`, the `steps` call, and `context-inbox read`.
- The record types and the store code were diffed between the tags v0.29.30 and v0.29.47.
- All release notes from 0.29.31 to 0.29.47 were read.

## Holds unchanged

| Surface | Result |
| --- | --- |
| `inbox call ... send_message -` | Same answer keys, same `message_id` and `questions[].key/prompt`. |
| `inbox call ... steps -` | Works as before. |
| Store layout and records | `v` 1, the same files and kinds. Only optional fields were added: `answer.images`, `stand_in`, `stands_for` and some message fields. A new file, `artifact-marks.jsonl`, is one that `context-inbox` never opens. |
| `context-inbox read` | One run copy gives the same records from both stores. A sent answer with a note, and a Skip, both written by 0.29.47, read correctly: the answer is recorded, and the skipped question stays open. |
| Start of 0.29.47 on an old store | No file of the project store was rewritten. |

## Changed: a picked card can no longer be replaced silently

Since 0.29.38 (#5618), a `supersedes` ref that names a question the owner has picked but not sent is refused, with `invalid_supersedes`, and nothing is sent. 0.29.30 replaced the card.

Where it hits us: at the plan gate, the message that closes a review carries `--done` and `--supersedes` on the build-or-park question (`skills/inbox/SKILL.md:74` (at commit 6285c65f)). If the owner ticked a choice there without pressing Send, the whole message is refused. `context-send say` then exits 1, and the close of the review is not sent either. The refusal text says to reply without `supersedes`, or to use the ref `<id>/<key>@<revision>` to replace the card on purpose.

## Older bug, present in both versions

`context-send` resends a message without its checklist only on `validation_error`, which `skills/inbox/SKILL.md:122` (at commit 6285c65f) documents. Both versions refuse a list of more than 12 steps with `invalid_arguments`, so the fallback never fires for an oversize list. The message then fails.
