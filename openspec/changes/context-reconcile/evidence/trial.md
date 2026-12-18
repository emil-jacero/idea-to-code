# Live trial of a whole run on the new commands

Date: 2026-12-18. Two scratch repos (a tiny Python greeter, each with a local bare remote and no GitHub host), with headless Claude Code sessions (`claude -p`) that loaded the plugin folder of this branch with `--plugin-dir`. The installed plugin is not enabled there, so only the branch's skills loaded. The owner's words: convert no live run; the trial runs only in a scratch repo.

- Run A, "Shout flag": a decided idea, taken through Idea, Build, Verify and the start of Ship.
- Run B, "Greet languages": an open idea, to put grill questions through the Inbox.

## Verdicts

A grill round: holds in part
An answer typed in the chat: holds
A resumed session: holds
The write stage prints the decisions: holds
A lead in Verify: holds
The Verify end report: holds

## A grill round

Run B made the Inbox thread first and recorded it with a `thread` event, wrote each question to the log with `context-record add question` before it sent it (one single-choice question and one multi-choice card, `kind: multi`), sent both in one message with `Recommended:`, `Stakes:` and `Holds up:` lines, and ended with a `stopped` event that names what waits. The owner had not answered when this record was written, so the read of the answers back into the log (`context-inbox read`) is not shown by this trial. The read is proven by the tests of the Inbox reader (S14, S17).

Run A asked no grill question: the idea left no choice open, and the session recorded its ten choices as decisions. A headless session has no Inbox tool unless the Inbox server is passed with `--mcp-config`. With no tool, run A put its one question in the chat, as the inbox skill says for a session with no Inbox tool.

## An answer typed in the chat

The tester typed "A." in run A's resumed session. The log holds an `answer` record by `owner`, source `chat:<session>`, with the choice label and the typed words as `quote`, about the open question.

## A resumed session

Run A was resumed with `claude -p --resume`. The session ran `context-print resume` (five times over the run), went on from the open question to Build, Verify and Ship, and asked no settled question again.

## The write stage prints the decisions

The write stage of run A ran `context-print decisions` and committed `decisions.md` in the change folder with the plan, after `context-record check --settled` passed.

## A lead in Verify

Verify's pass 1 of run A found one possible test smell. The debt log holds it as D1 (`debt.py list --change shout-flag`), and the log holds a `lead` record with `debt: D1`, its file and line and `found_by: smell`.

## The Verify end report

The end report of run A gives the `Verify rules:`, `Base:` and `Pass:` lines, one heading per check with `No finding.`, `## Open from earlier passes`, `## Leads` with the lead and its debt entry, `## Outside the change` and `## Answered`. Two lines at its end repeat one note ("the change shout-flag holds no design"), a small fault of the report's tail.

## The capture hooks

Each hook ran from the branch's `hooks.json`; times from the debug log of Claude Code, against each timeout:

- A typed prompt: `prompt` 80 to 966 ms (timeout 5 s); `propose` ran in the background and wrote a `proposal` record by `model`.
- A stop: `stop` 117 and 345 ms (timeout 10 s).
- A compaction: `compact` and `compaction.py pre`, `post` and `start` each ended with status 0, `start` in 44 ms (timeouts 10 s). The trial started the compaction with `/compact`; a compaction that the harness starts by itself was not reached in a short session.
- A session end: `end` ended with status 0 (timeout 2 s).
- An Inbox wake: not shown. A headless session is not woken by a reply, so no reply arrived during a session.
