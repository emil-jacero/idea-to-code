# How the Plannotator Inbox works: threads, Board and cards, review

Question: how do the Inbox's threads, Board, cards and reviews work, each on its own, and how do they interact?

Researched 2026-12-07 against Plannotator 0.29.21.

## Files in this folder

- `inbox-explainer.html`: the explainer page. It is also published as a private artifact: https://claude.ai/artifact/6wEzwf96gnYJRMPZwnG21t
- `inbox-help-0.29.21.txt`: the output of `plannotator inbox --help`, the primary source. "help §X" below points at its sections.

## Sources

1. `plannotator inbox --help` (saved here as `inbox-help-0.29.21.txt`).
2. `plannotator card --help` and `plannotator review --help`.
3. `plannotator inbox capability` and `plannotator inbox status`, run 2026-12-07.
4. The Inbox data folder, `<home>/.plannotator/inbox/`, read-only: `projects/idea-to-code-5a98ae/*.jsonl`, `board.json`, `initiatives.jsonl`.
5. `plannotator inbox call read_thread` with `asked_by: anyone` and `include_resolved: true`.

## Answer in one line

Threads carry the conversation. Cards on the Board track where each piece of work stands and point at threads. A guided review is a special message inside a thread that ends in a verdict. Cards never follow threads by themselves: only the agent's card calls, and a PR merge while the Board is open, move a card.

## Findings

### The Inbox

- One local window per machine, bound to 127.0.0.1. The person can publish it over their tailnet; agents and MCP answer only locally. (help §What it is; source 3: running at `localhost:36223`)
- Everything is filed by project, one per repo or folder. (help §What it is; source 4: `projects/<name>-<hash>/`)
- Agents reach it through the `plannotator_inbox` tool, the stdio MCP server `plannotator inbox mcp`, or HTTP as a last resort. (help §How to reach it)
- Capabilities on this machine: board, checklist, decision_mode, code_review, chapter_diagrams, bro_mode and canvas are on; routines and float_drafts are off. (source 3)

### Threads

- Routing, first rule wins: `reply_to` a message id puts the message in that thread; a `thread` name puts it in the newest open thread of that name in the project, from any session; with neither, it starts a new thread. A resolved thread's name starts a new thread. (help §Threads)
- What a message can carry:
  - markdown with pictures in place;
  - attachments the person can annotate (code with line comments, video with timed comments);
  - `:::question`, `:::question-multi` and `:::question-text` blocks;
  - `:::action`, `:::run` and `:::secret` blocks;
  - `Stopped:`, `Holds up:` and `Replaces:` lines;
  - a steps checklist per session, and a list of PRs. (help §send_message, §Asking the reviewer questions, §Only in the Inbox, §Action items, §Commands the person runs, §steps, §thread_pulls)
- Question states: open, picked (not sent), sent, skipped, replaced, closed. (help §read_thread; source 4, `questions.jsonl` with kinds `single`, `text`, `action`)
- Replies: one Send gathers every answer for a session into one reply, in this order: the person's words, "Answers to your questions", feedback on the message text, annotations on files. Questions left unanswered stay open, and the agent is told not to re-ask them unchanged. (help §Where replies go)
- Wake: in Claude Code the reply arrives in the asking session once it is idle, as a message that starts `Plannotator Inbox: <title> (<reply id>)`. "Send now" injects it at the next step. (help §Where replies go)
- The person's list has the sections Priority, Stopped on you and Holding up work, then the rest. They can also snooze a thread, set it aside, Re-ask, react, tag another session with `@`, or start a thread with a session. (help §send_message `priority`, §Only in the Inbox, §Where replies go; source 5 shows the sections `new`, `quiet` and `stopped`)

### Board and cards

- The Board is a capability. While it is off, `card` answers `board_off`. (help §card)
- Columns, as the help defines them:
  - `backlog`: not asked for yet;
  - `todo`: asked, not started (the default);
  - `in_progress`;
  - `in_review`: the agent's part is handed over, with a "You: …" line;
  - `done`;
  - `dropped`: needs a reason.
  - The column says where the work stands, not whose move it is. (help §card; source 2)
- A card holds `title`, `say`, `you`, `threads`, `prs`, `refs`, `initiative`, `heard_at` and `agent`. (source 4, `cards.jsonl`)
- A card belongs to the session that created it. `card list` lets a new session pick its work back up. Only the person can move a card out of backlog, or restore one they dropped. (help §card)
- A card is its own record: it never changes a thread or the person's list. (help §card)
- Auto-ship: the Board moves a card to done once every `pr`-linked PR has merged and none is open. This happens only while the Board is open, and never for Bitbucket. A `ref` link never moves a card. (help §card)
- Board launch: the person can start an agent session from the Board, choosing the agent, model, effort and folder. It writes a message with `board_request: true` and a `launch` record. The agent then creates a card linked to that thread. Observed: the "Chief of staff explore" card, launched 2026-12-06. (source 4, `messages.jsonl` and `cards.jsonl`; my reading of the records, not stated in the help)
- Initiatives group the cards of one larger effort. (help §card; source 4, `initiatives.jsonl`)

### Review

There are three distinct mechanisms:

1. **Guided review.** The agent calls `get_guide_brief`, then `submit_guide` with `review: true` and the exact patch. The person sees it in a thread: chapters beside the full diff, then Approve or Send feedback. The verdict and line comments come back as the person's reply. The agent does not wait. (help §get_guide_brief, §submit_guide) On disk, the message carries `guide` (title, chapters, files, additions, deletions) and `guide_reviewed` (a tick per chapter). The reply carries `review_verdict: {of, verdict, comments}`. (source 4)
2. **Walkthrough.** `submit_guide` with `walkthrough: true` shows code as it is now. It has no patch and no verdict. (help §submit_guide)
3. **Review session.** `plannotator review`, `plannotator annotate` or a plan review opens its own browser tab outside the Inbox. With `--gate`, the agent waits for the sign-off. (source 2; help §When to use it, "Do not use it for")

### How they connect

| From | To | Effect | Automatic |
|---|---|---|---|
| Card | Thread | The card shows the thread's open questions; "You: …" opens the thread | yes (help §card) |
| Thread | Card | nothing | no: the agent moves the card (help §card) |
| Reply | Session | wakes the asking session | yes (help §Where replies go) |
| PR merged | Card | moves the card to done | only with the Board open, not Bitbucket (help §card) |
| PR | Thread | live state shown on the thread's row | yes (help §send_message `pulls`) |
| Guided review | Thread | it is a message there; the verdict is the person's reply | yes (help §submit_guide) |
| Board launch | Session and thread | starts the agent and opens a thread | yes; the agent makes the card (source 4) |

### On disk

Each project folder `<home>/.plannotator/inbox/projects/<name>-<hash>/` holds append-only logs, where each change appends a new version line:

- `messages.jsonl`
- `questions.jsonl`
- `cards.jsonl`
- `steps.jsonl`
- `pulls.jsonl`
- `annotations.jsonl`

At the root of the inbox folder: `board.json`, `initiatives.jsonl`, `agents.json`, and `blobs/` (the versions of sent files). (source 4)

The idea-to-code project on 2026-12-07 held:

- 11 threads and 175 messages;
- 146 questions and 4 action items;
- 33 cards: 17 done, 6 in_progress, 4 in_review, 3 todo, 2 backlog, 1 dropped;
- 1 guided review.

(source 4, latest version of each id)

## Observations (my reading, not the owner's words)

1. The Board is only as fresh as the agent's last card call.
2. Threads are shared across sessions, but cards and checklists belong to one session.
3. Replies are batched per session, so agents should supersede questions rather than re-ask them.
4. "Review" means three different things. Choose by whether the agent should wait.

## Not settled

- What the card fields `aside_from` and `sent` mean. Both are present in `cards.jsonl`, and the help does not describe them.
- The full list of the person's list sections. The help names Priority, Stopped on you and Holding up work; source 5 showed only `new`, `quiet` and `stopped`.

The copy in this folder has local paths replaced by `<home>` and long dashes by commas, for the tree check of the repo.
