# Plannotator capabilities: Review, Inbox, Board (read-only, 2026-12-07)

Version read: `plannotator 0.29.21`. Sources: `plannotator --help`, `plannotator inbox --help`,
`plannotator card --help`, the `get_guide_brief` action of the Inbox tool, the descriptions of
the two tools in a Claude Code session, and Plannotator's own `plannotator` skill. Nothing was
sent to an Inbox for this note. Inferences are marked.

## 1. The three surfaces

| Surface | Tool in Claude Code | What it is | Blocks the session |
| --- | --- | --- | --- |
| Review (the old one) | `plannotator`, actions `annotate`, `review`, `last`, `list`, `close` | One browser page per call, on a local port. `gate: true` adds Approve. | The agent ends its turn and waits for one message. |
| Inbox | `plannotator_inbox`, actions `send_message`, `read_thread`, `search`, `resolve_message`, `submit_guide`, `get_guide_brief` | One window per machine, with threads per project. | No. The reply wakes the session. |
| Board | `plannotator_inbox`, action `card` | One card per piece of work, in a column. Part of the Inbox window; off by default. | No. |

In `agy` (Antigravity) there is no plugin tool: the Inbox is reached through the stdio MCP
server `plannotator inbox mcp`, and a reply arrives in the conversation by itself. From a
shell, `plannotator inbox call <action> <json>` runs any action and prints JSON, and
`plannotator card ...` is the Board.

## 2. What the Inbox does that the old Review does not

- **Questions as cards.** `:::question`, `:::question-multi`, `:::question-text`. First line
  the question, then one to three sentences of context, choices `- [ ] label, why`, then
  `Recommended: <label>` on its own line. Never "(recommended)" in a label, never the
  recommendation moved first. About 8 questions a round.
- **Decision lines.** `Stakes:`, `Shows:`, `Why:`, `Reversible: no, <why>`, and under a choice
  `Pros:`, `Cons:`, `Prototype:`. `Stopped: <why>` when the agent cannot go on; `Holds up:
  <work>` when it goes on and named work waits. `Where:`, `Before:`, `After:` for a question
  that proposes a change of words, a screen, code or a setting.
- **Files to annotate.** `attachments` on `send_message`: Markdown, text, config, HTML, Mermaid,
  Graphviz, code, images, video. The owner's comments on the files, line-anchored, come back in
  the reply. An attachment has no Approve button (inferred from the guide: a verdict is named
  only for `submit_guide` with `review: true`).
- **Guided review of a code change.** `get_guide_brief`, then `submit_guide` with `guide` and
  `patch` (the exact `git diff <merge-base>`). `review: true` asks for a verdict: the owner
  reads the guide beside the full diff, comments on lines, then Approve or Send feedback. The
  verdict and the comments come back as the reply in the thread. `walkthrough: true` explains
  code as it is, with no verdict. Code diffs only. The brief names no size limit for `patch`.
- **Threads.** One thread per work stream. `thread` is a name shared across sessions of the
  project; `reply_to` writes into an existing thread. A thread the owner started is named by
  the first reply.
- **Steps.** `steps` on `send_message`: the owner's checklist for the thread, at most 12, each
  `todo`, `doing`, `done`, `waiting` or `dropped`. Started when the owner gives the go-ahead on
  work with several steps.
- **Pull requests.** `pulls` on `send_message` puts the live state of a pull request on the
  thread's row. `plannotator inbox export-decisions --thread <id> --pr <ref>` writes the
  thread's decisions into the pull request.
- **Action items.** `:::action`: only for a true blocker that the owner must clear outside the
  conversation, such as a merge the agent may not make. `:::run` and `:::secret` for a command
  or a secret on the owner's machine.
- **Housekeeping.** `supersedes` and a `Replaces:` line withdraw a question that no longer
  applies; `answered_in_reply` records an answer given in words; `resolve_message` archives a
  thread with nothing left in it.
- **Reach.** The Inbox window is one address, and the owner may publish it over a tailnet. An
  old Review page is a new local port per call, which another device does not reach unless the
  call passes `tailscale: true`.

## 3. The Board

- `card` ops: `create`, `move`, `say`, `link`, `ship`, `drop`, `list`.
- Columns say where the work stands: `backlog` (nobody asked yet), `todo` (asked, not started),
  `in_progress`, `in_review` (the agent's part is handed over; needs `you`, what the owner
  owes, and the thread where the owner makes the call), `done`, `dropped` (needs `reason`).
- A title is 2 to 5 words. Where the work stands goes in `say`, one line.
- A question asked mid-work leaves the card in `in_progress`.
- `pr` links a pull request; the Board moves the card to `done` when every linked pull request
  has merged. `initiative` groups cards of one large effort.
- While the Board is off, every call answers `board_off` and writes nothing.

## 4. What Plannotator's own guide says about a sign-off

The Inbox guide lists, under "Do not use it for": "A sign-off on this plan, document or diff
before you go on: use a Plannotator review (plan review, `plannotator annotate`, `plannotator
review`)". Plannotator's `plannotator` skill says the same. So an agent that reads only
Plannotator's guide picks the old Review for a gate. The same guide offers `submit_guide` with
`review: true`, which does take a verdict on a diff in the Inbox. A skill of this plugin that
wants the gate in the Inbox has to say so in its own words, because Plannotator's guide points
the other way.

## 5. What an Inbox gate can be built from

| Gate | Old Review | Inbox |
| --- | --- | --- |
| Plan gate (the change folder, Markdown) | `annotate`, target the folder, `gate: true` | `send_message`: the criteria that held, the files of the change in `attachments`, and one `:::question` with the three answers of the gate. Comments on the files come back in the reply. |
| Result gate (the diff of the working branch) | `review`, `options.base`, `gate: true` | `submit_guide` with `review: true`: a guide in chapters and the exact patch. Approve or Send feedback, with line comments. |

Both Inbox forms were used once in a real session on 2026-12-06 and returned line-anchored
comments and an approval (see `../01-session-analysis/findings.md`).

## 6. Limits

- The Inbox and the Board exist only where the owner turned them on; a call answers that the
  Inbox is off, or `board_off`.
- The guide changes between releases (0.29.17 to 0.29.21 within two days). A skill that copies
  its syntax goes stale; `plannotator inbox --help` is the current text.
- A wake needs a harness that supports it. A scripted run (`claude -p`, `agy -p`) is not woken:
  it reads the thread later with `read_thread`.
- `submit_guide` takes the whole patch inline. A large diff costs the sending agent that many
  tokens; one session handed the guide to a sub-agent for that reason.
