# What Plannotator gives a router of subagents

Date: 2026-12-06. Source: `plannotator inbox --help`, `plannotator --help` and `plannotator card --help` of plannotator 0.29.17 on this machine, and the schema of the `plannotator_inbox` tool in a Claude Code session. Each claim names the section of the guide that owns it.

## One-line answer

The Inbox already holds most of what a chief of staff needs to report through: one thread per work stream, question cards with `Stopped:` and `Holds up:`, a Board card per piece of work, a checklist per thread, and three review surfaces. It also states two rules that shape the router: a started agent reports to its starter, not to the person, and an agent that gathers other agents' questions passes the answers back.

## The surfaces

| Surface | What it is | How an agent uses it | Source |
|---|---|---|---|
| Thread | One stream of work in the Inbox | `send_message` with `thread` (a name, joined across sessions) or `reply_to` | Threads |
| Question card | A decision only the person can make | `:::question`, `:::question-multi`, `:::question-text` in `body`; about 8 a round | Asking the reviewer questions |
| Action item | A blocker the person must clear outside the chat | `:::action`; never for a decision or a status | When to use it; send_message |
| Board card | Work that outlasts a reply | `card` op `create`, `move`, `say`, `link`, `ship`, `drop`, `list` | card |
| Initiative | A group of cards of one extensive effort | `initiative` on `create` or `say` | card |
| Checklist | The person's high-level steps of a thread | `steps`, at most 12, 80 characters each | steps |
| PR list | The pull requests a thread answers for | `pulls` on `send_message`, or `thread_pulls` | thread_pulls |
| Guided review | A walk through a finished diff, with a verdict | `get_guide_brief`, then `submit_guide` with `review: true` | submit_guide |
| Annotate | A file, folder or URL the person marks up | `plannotator` tool, action `annotate`, `gate: true` for a sign-off | `plannotator --help` |
| Code review | A diff or a PR in the review UI | `plannotator` tool, action `review` | `plannotator --help` |
| Priority | The top of the person's list | `priority: true` on `send_message`, only when the person said so | send_message |

## Rules that shape a router

1. **A started agent reports to its starter.** "If another agent started you, report to it instead." (When to use it). So subagents send nothing to the Inbox. The router is the one voice.
2. **One thread per work stream.** "One thread per work stream, unless the person says otherwise." (When to use it). A thread name joins "the newest open thread of that name in this project, from any session" (Threads), so a router and a later session share a stream by name.
3. **The router may gather questions.** "When you gather questions from other threads into one thread, archive each old thread with resolve_message and moved_to instead of writing a withdrawal into it. Pass the person's answers on to the agents whose threads you archived this way." (send_message, `supersedes`). The Inbox already expects an agent in this role.
4. **Options from another agent arrive as one question.** "When another agent designs the options for you, ask it for, per option: a label, one screenshot, one HTML file that shows only that option, what it means, pros and cons; when it returns a report, send its options as one question as above, not the report." (send_message). This is a return contract for design subagents.
5. **A card states where the work stands, not whose move it is.** Columns: `backlog`, `todo`, `in_progress`, `in_review`, `done`, `dropped`. `in_review` needs `you`, one line of what the person owes, and should link the thread where they decide (card).
6. **A card belongs to the session that made it.** "The card is your session's: list shows it as yours." `list` is the way back after a compaction: "Read it after a compaction or in a new session to pick your work back up." (card). The Board is state that survives the router's context.
7. **A question that stops work says so.** `Stopped: <why>` only when the agent cannot go on; `Holds up: <name>; <name>` names the work that waits while the agent goes on; each needs a `Stakes:` line (Only in the Inbox; Decision lines). A router with ten lanes can name exactly which lanes one decision holds.
8. **Stale questions are withdrawn.** `supersedes` or a `Replaces:` line closes a question that no longer applies (send_message). A router must do this as lanes finish or change.
9. **No routine progress in messages.** The tool says "never send routine progress". Progress goes on the card (`say`) and the checklist (`steps`), which "notifies no one".
10. **Replies wake the session that sent.** In Claude Code the reply "arrives in your session by itself as a new message once the session is idle" and Send now delivers it mid-turn (Where replies go). Other harnesses differ: Codex, Qwen, T3 Code and Antigravity get one wake; OpenCode 1 and plain MCP clients get none and must call `read_thread`.
11. **The person can steer from the Inbox.** They can start a thread with a live session, tag a second session into a thread with `@`, or hand a thread to another session (Where replies go). A router has to treat an incoming thread as new work to route.

## Limits

- At most 12 steps per checklist, 80 characters per step and per note (steps).
- About 8 questions a round (Asking the reviewer questions).
- The Board and the checklist are capabilities the person turns on; off, `card` answers `board_off` and `steps` answers `steps_off` (card; steps).
- In Pi and OpenCode the inbox tool costs about 4,275 tokens on every request (Connecting yourself). A subagent that does not need the Inbox should not carry it.
- A scripted run (`claude -p`, `codex exec`, `agy -p`) is never woken by a reply (Connecting yourself; Where replies go).
- The guide lists "DeepSeek Harness" (`dsh`) as a host with its own Plannotator plugin, `@plannotator/dsh` (Connecting yourself). So `dsh` in `dsh-superagent-prototype` most likely names that harness.

## Not settled

- Whether a subagent started inside a Claude Code session carries the parent's `agent_session` when it calls `plannotator_inbox`, and so whether its cards and threads show as the parent's. The guide says the tool fills `agent_session` and does not speak of subagents. A small runnable check settles it.
- Whether a background session started by the router (a separate session, not an in-process subagent) can be woken by a reply to a thread the router owns. The guide says replies return to the session that sent the message.
- How many cards and threads the Board and the list stay readable with, when one router runs many lanes. No number in the guide.
