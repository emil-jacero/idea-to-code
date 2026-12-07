# 02: Session start and thread routing in the Plannotator Inbox

Date: 2026-12-06. Plannotator 0.29.17 (binary and running Inbox, `plannotator inbox status --json`: `"version": "0.29.17"`, `"cli_version": "0.29.17"`). Claude Code 2.1.337. The Claude Code plugin in the cache is older: 0.28.32.

## One-line answer

One session can own many threads and cards, and it gets one wake per reply, in order, each naming its thread; the New thread dialog can address a live session as well as start a new one, so "it always creates a new session" is not true; but no agent call can start a session, tag or message another session, or redirect the person's reply, and sub-agents share the parent's identity, so cross-session routing goes through the person, or through the orchestrator asking the lanes' questions again in its own thread (`resolve_message` with `moved_to`).

## Sources and how to read the citations

- **help**: `plannotator inbox --help` (632 lines, read in full), cited by section name. `plannotator --help`, `plannotator card --help`, and the `--help` of `inbox projects`, `call`, `connection`, `pulls`, `steps`, `capability`. `inbox status --help` and `inbox mcp --help` print the same guide. The only help topic is `before-after` (213 lines, about question blocks; nothing on routing).
- **plugin**: the installed plugin, version 0.28.32, read-only. Root: `$HOME/.claude/plugins/cache/plannotator/plannotator/0.28.32`. Cited as `hooks/mod/<file>:<line>` under that root.
- **binary**: the readable source text inside the installed 0.29.17 `plannotator` binary (`strings`, then search). Cited by the module path the binary names, for example `packages/server/inbox-launch-claude.ts`. No line numbers exist there. This source was not on the task's list. It was added because the plugin on disk is 0.28.32 and session start from the Inbox came later (0.28.52), so the plugin cannot answer question 1.
- **local source 0.28.32**: the Plannotator source tree that the plugin marketplace entry points at, cited by repo path. It is one minor version behind the binary.
- **secondary**: the public release notes of v0.28.52 on GitHub (backnotprop/plannotator). Used once, marked.
- **read-only commands run**: `plannotator inbox status --json`, `plannotator inbox projects --json`, `plannotator sessions`, `plannotator card list --anyone --json`, bare `plannotator inbox capability` (it only lists), `plannotator routine --help`, `plannotator inbox swarm --help`. No message was sent, no card changed, nothing resolved.

**A version gap that shapes several answers.** The wake, the tool and the session identity in a Claude Code session come from the plugin (0.28.32). The threads, cards, session start and the window come from the binary (0.29.17). Where the two differ, the note says which one speaks.

## 1. The New thread dialog and its `To` field

**`To` names one target, of two kinds.**

- A **live session**: one row per live session, grouped by project. Binary, `packages/server/inbox-compose.ts`: `const target = prepared ? { ...prepared.to, root: prepared.project.root } : live.composeTarget(body.to);` and the refusal "That session is not live any more: nothing was sent. Pick a live session, or save it as a draft." Local source 0.28.32, `packages/inbox/compose/model.ts:11`: "One live session with the project it works in: what To names."
- A **start row**: "New <agent> session in <project>". Binary, window code: `` `New ${V.name} session in ${V.project.name}` ``. The words "New Claude Code session" are the placeholder of a name field, with the label "Name the new Claude Code session". The server takes `to.launch` as `{ agent, project_id }`, `{ agent, folder }` (existing, to create, or a git clone) or `{ agent, scratch: true }`, with model and effort (`packages/server/inbox-launch.ts`, `target(to)`).

**Not several.** Binary, `inbox-compose.ts`: "tags: not taken in a New message." Tags in a New message are taken only while the experimental swarm is on, and it is off here: `plannotator inbox swarm --help` answers "swarm_off: Swarm is off in this Inbox (experimental: PLANNOTATOR_EXPERIMENTAL=swarm)."

**Not an agent kind alone.** A start row is always an agent plus a place (project, folder or scratch folder).

**What decides the list.**

- Live sessions: plugin, `hooks/mod/inbox-contract.ts:853-859`: "A session is live while its connection polled within this long (plan step 8): New message is addressed only to a live session." The value is 30 s. A busy session is live too; the row shows "Working" or "Idle".
- Start rows: only when starting agents is on and the agent is ready. Binary, `resolveInboxLaunch`: `enabled: whole ?? parseLaunchFlag(value.enabled) ?? platform !== "win32"`. The `inboxLaunch` key is absent from this machine's `config.json`, so it is on by default. Ready means (binary, `packages/server/inbox-launch-claude.ts`, `available`): `claude` on the PATH, Claude Code at least 2.1.314, the Plannotator plugin on, the Inbox tool on, signed in. The agents the Inbox can start itself are Claude Code, Pi, Codex and OpenCode (`ownHosts`); T3 and Orca are places to start in.
- Secondary (release notes v0.28.52): "In To, pick New Claude Code session or New Pi session, choose a project or New scratch folder, write, and press Send." and "When it is off, New message only messages sessions that are already running."

**How the Inbox starts a new Claude Code session.** Binary, `packages/server/inbox-launch-claude.ts`, `createClaudeHost.start`:

```
const base = ["--bg", "--name", name, "--settings", input.settingsPath, ...input.choice ?? [], ...]
... await run([...base, ...input.mode ? ["--permission-mode", input.mode] : []], input.folder, ...)
```

- Command: `claude --bg --name <name> --settings <a settings file the Inbox writes> [model and effort flags] [--permission-mode auto | bypassPermissions]`.
- Folder: the chosen project root, folder or scratch folder.
- Kind: a background session, no window. The default place is `startIn: "inbox"`; `inboxLaunch.startIn` can be `rex`, `t3` or `orca` instead.
- After the start it finds the session id with `claude agents --json --all --cwd <folder>` and writes it as the thread's addressee (`store.settleLaunch(root.id, { to: { host: used.agent, session: result.session }, ... })`). The first message then reaches the new session through the normal poll, as a new thread.
- The settings file sets `PLANNOTATOR_LAUNCH` and `PLANNOTATOR_LAUNCH_KEY`, allows the Inbox tool, and adds a `PermissionRequest` hook that runs `plannotator inbox permission-hook`, so permission prompts show in the thread. Help, "Commands and flags": "Claude Code's permission hook in sessions the Inbox started (their settings file runs it). Never run it."
- Seen here: the shell of this research run has `PLANNOTATOR_LAUNCH=lch_...`, so the session that asked for this research was itself started from the dialog.

## 2. One session, many threads

**Yes, one session can own many open threads.** Help, "When to use it": "One thread per work stream, unless the person says otherwise." Help, "Threads": a `thread` name is "the newest open thread of that name in this project, from any session". `read_thread` without an id lists "only the ones you sent in". Seen in `card list --anyone --json`: one session (`7a34bde2`) holds 4 cards linked to 2 different threads; another (`f4c29f79`) holds 8 cards.

**Trap.** The tool text in a Claude Code session comes from the old plugin and says: "Without it, your messages join your session's open thread." (`hooks/mod/inbox-contract.ts:188`). The 0.29.17 help says the opposite: "Neither: a new thread." An orchestrator should pass `thread` or `reply_to` on every send.

**Replies in thread A and thread B close together: one wake per reply, oldest first, never batched.**

- The Inbox hands out the waiting replies sorted by sequence. Binary, `packages/shared/inbox/store.ts`, `pendingReplies`: `return out.sort((a, b) => a.seq - b.seq).map((entry) => entry.message);`
- The plugin delivers one at a time. `hooks/mod/inbox.ts:826-832`: "Deliver the oldest waiting reply as a turn, once". It waits for two idle ticks of 1 s (`hooks/mod/inbox.ts:662`: `this.idleTicks >= 2 || urgent`). So reply B becomes its own turn after the turn of reply A ends.
- A prompt the person typed goes first. `hooks/mod/inbox.ts:25-28`: "a prompt the person typed, or a `/clear`, queued during a turn goes first".
- Inside one thread, answers on several messages come as one reply. Help, "Where replies go": "The person answers in one reply per session, even when the answers are on several of your messages".

**What a wake carries.**

- First line: `Plannotator Inbox: <title> (<reply id>)`. Help, "Where replies go": "The title is the thread's short name, or `a reply` when it has none".
- A fixed second line saying what it is (a reply, a new thread, a tag, a hand-off, a Re-ask).
- The person's words, verbatim, then the answers and their comments.
- A closing line with the thread id. With the installed plugin it reads `[thread <id> · more: <tool> read_thread · how it works: plannotator inbox --help]` (`hooks/mod/inbox-contract.ts:779-783`). The 0.29.17 help describes a newer wording (`[Thread <thread id>...]`, then `[for context: read_thread ...]`). Either way the reply id and the thread id are both there.
- Help, "Threads": take the id "from the Inbox (the wake's `(<reply id>)`, a read_thread result), never from memory or an earlier summary."

## 3. A new thread addressed to a live, busy session

**When it is delivered.**

- At idle by default. Local source 0.28.32, `packages/inbox/compose/model.ts:240`: "is working; it takes this when its turn ends." and "takes it as its next turn."
- Mid-turn when the person presses Send now. Help, "Where replies go": "it arrives in the turn you are in, at your next step: answer it before you go on." The plugin puts it into the running turn as a user row (`hooks/mod/inbox.ts:31-37`), on Claude Code 2.1.301 or later (`hooks/mod/inbox.ts:74-82`).
- By itself after 5 minutes of waiting on a busy session that can take Send now. Binary, `packages/core/inbox-delivery.ts`: `INBOX_AUTO_SEND_AFTER_MS = 5 * 60000;` and store `autoSendDue`, which marks the message `deliver_now_by: "auto"`. The help does not mention this.
- It arrives on the same poll as a reply. `hooks/mod/inbox.ts:38-39`: "A New message the person addressed to this session (plan step 8) arrives on the same poll and takes the same path."

**What the session has to do.** Help, "Where replies go": "Say how you will handle it before you start, and answer with `reply_to` set to the id on its first line, so your answer lands in that thread; name this thread on that reply with `thread` (a few words)."

- Naming: "The first name you give sets it, once" and "Only the session the thread is addressed to may name it" (help, send_message). When the person typed a thread name in the dialog, no name is asked (`hooks/mod/inbox-contract.ts:503-510`: "Absent once a name is set (by the person in compose, or by an agent)").
- The second line of the wake warns: "It may be unrelated to what you were doing; say how you will handle it before you start." (`hooks/mod/inbox-contract.ts:717-718`).
- The Board checkbox: the message then ends with a `<plannotator-board-request>` block. Binary, `packages/core/inbox-cards.ts`: "The person turned on Board tracking for this thread (thread_id ...). If no Board card links it yet (card op list, asked_by anyone, shows them), create card(s) for the work they asked for and link each to it".

## 4. Hand-offs and tags between sessions

**Only the person hands a thread over or tags a session.**

- Help, "Where replies go": "Agents do not tag each other."
- Help, "Tools": "Agents ask, the person decides: no tool answers a question, approves or sends anything for the person."
- The MCP tools in the binary are `send_message`, `read_thread`, `search`, `resolve_message`, `snooze_thread`, `thread_pulls`, `submit_guide`, `get_guide_brief`, `card`, `steps`, `routine`. None takes a recipient session. `send_message` is "Post a markdown message to the person."

**What each side receives.**

- A tagged session: "The person tagged you in a Plannotator Inbox thread that another session owns. Their reply follows as they wrote it; parts of it may be meant for the other session, not for you." (`hooks/mod/inbox-contract.ts:586-587`). It reads the thread first and answers only its part with `reply_to`.
- The owner gets the same reply plus: "This reply also tags ... (other sessions); each gets it too. Leave what is addressed to them to them." (`hooks/mod/inbox-contract.ts:598-601`).
- A hand-off. Help, "Where replies go": "the wake's second line says what they meant: added to the thread (work alongside its owner; their later replies come to you only when addressed to you), handed the thread (it is yours now), or, when it was yours, handed to another session (stop work on it)."
- A reply to a session that has ended, sent to another one the person picked: "This reply was written to another ... session that has ended. Read the thread with read_thread to see what it asked, then answer with reply_to ..." (`hooks/mod/inbox-contract.ts:749-751`).

**Agent-side calls that come close.**

- `resolve_message` with `moved_to` moves questions, not a thread (see 7). The session whose questions were moved gets a note. Binary, `packages/core/inbox-questions.ts`: "Your questions in {from} ({from_id}) were moved to another thread by {agent}: {to} ({to_id}). Don't wait on them here. The person answers there, and {agent} gets the answer."
- Any session may write in any thread of its project, by `reply_to` or by the same `thread` name ("from any session"). The person's reply then goes to the author of the message it answers. Binary, `packages/shared/inbox/store.ts`, `recipientOf`: `return { host: asked.author.host ?? null, session: asked.author.session };`. So an agent can step into a thread; it cannot send the person's reply to someone else.
- No call addresses a message to another agent's session. The experimental swarm would (`plannotator inbox swarm say "<text>" [--to <name>]`, a "ghost thread" between agents that the person starts), but it is off here and not in the help.
- A routine makes the Inbox start a session on a schedule, but routines are off here and `plannotator routine --help` says: "Make one only when the person asks for work that runs on its own, on a schedule."

## 5. Sub-agents and identity

**The guide.** Help, "When to use it": "If another agent started you, report to it instead." The tool description repeats it (`hooks/mod/inbox-contract.ts:124-125`).

**Why a sub-agent shares its parent's session id.**

- The tool call of a sub-agent goes through the same hook, and the hook drops the sub-agent's id. `hooks/mod/register.ts:493-497`: `const { tool: _tool, tool_use_id: _id, agentId: _agent, consent: _consent, ...args } = e`.
- The Inbox link belongs to the session, found by `$.session.id()` (`hooks/mod/register.ts:366-370`), and it fills the identity itself. `hooks/mod/inbox.ts:542-547`: `agent_session: this.options.sessionId`. The agent cannot set it: `agent_session` is one of the filled arguments, and "They never appear in the agent's schema, except `project_path`" (`hooks/mod/inbox-contract.ts:31-37`).
- So the tool reads the session from the engine, not from an environment variable. This closes the open point of evidence 01 ("How the tool learns the session").
- Shell calls are the other path. `hooks/mod/register.ts:65-67`: "`PLANNOTATOR_SESSION_TAG=claude-code:<session id>` in the environment every process the session starts inherits". A sub-agent's Bash runs in the session's environment, so `plannotator card` and `plannotator inbox call` from it also write as the parent.
- A reply wakes the main loop, never the sub-agent: the plugin submits it with `$.prompt.submit` (`hooks/mod/register.ts:180-182`).

**`CLAUDE_CODE_CHILD_SESSION`.** The plugin 0.28.32 never reads it (no match in the plugin). The 0.29.17 binary reads it in two places: the stdio server trusts `CLAUDE_CODE_SESSION_ID` only when `CLAUDECODE` is `1` and `CLAUDE_CODE_CHILD_SESSION` is not set (`apps/hook/server/inbox-mcp-shim.ts`, `inboxClaudeMcpSessionFromEnv`), and the Inbox drops it, with every `PLANNOTATOR_*` variable, from the environment of a session it starts (`packages/server/inbox-launch-env.ts`, `PER_SESSION_CLAUDE` and `SPAWN_DROP`). In this run's shell it is `1`, next to `PLANNOTATOR_LAUNCH`. Whether it marks a sub-agent or any background session is not settled.

**A separate `claude` process.**

- Interactive or `--bg`: it gets its own id. Its own plugin instance sets its own tag (`hooks/mod/register.ts:374`) and polls under its own `$.session.id()`. The Inbox's own start path relies on this: it starts `claude --bg`, reads the new `sessionId`, and addresses the thread to it (see 1).
- `claude -p`: the plugin stands down. `hooks/mod/register.ts:401-404`: "`-p` and SDK runs keep the classic, blocking flows." and `if (!e.isInteractive) return null`. Such a child, started from a session's shell, inherits the parent's `PLANNOTATOR_SESSION_TAG`, so its shell calls write as the parent unless it passes `--session`. Read from the code, not run.

## 6. The Board for an orchestrator

**Who owns a card.** The session that made it. Help, card: "The card is your session's: list shows it as yours." A sub-agent's card is the parent's (see 5).

**Can one session keep cards for work that others do?** Yes. Nothing ties a card to who does the work; a card links threads, PRs and refs. Help, card: "A card is its own record: it never changes a thread or the person's list."

**Can a second session move or `say` on the first one's card?** By the code, yes, inside the same project. The refusals the help names are only `card_backlog_person_only`, `card_dropped_by_person`, `card_other_project` and `board_off`. The binary's `updateCard` (`packages/shared/inbox/store.ts`) has no check of the calling session against the card's `agent`; it records the writer as `heard_by` and leaves `agent` as it was. So the card stays listed under the session that made it. Not exercised here (no writes). In today's data every card's `heard_by` equals its `agent`.

**What `list --anyone` shows.** Run here: 16 cards of four sessions in this project, with `agent` (host, session, name), `column`, `said`, `you`, `threads`, `prs`, `refs`, `initiative`, `heard_by`, `sent`. The default list is the caller's own. Help: "list: your cards in this project (`asked_by: "anyone"` for every card here)". Done and dropped need `include_resolved` (`--all`).

**Initiatives.** Help, card: "put a card in one only when it is part of an extensive effort that spans several cards or PRs, and reuse an initiative that fits". An agent sets one by name on `create` or `say`; `initiative_delete` removes it and "its cards stay". The list here names five initiatives with 39 cards in all, more than the 16 cards of this project, so initiatives span projects.

**The person can start work from the Board.** Binary, `packages/core/inbox-cards.ts`: a card the person sends arrives as a message ending "(This is ... on my Board... It is yours now: move it there as the work goes.)", and "only the person sends a card to an agent" (`store.createCard`). Help: a backlog card "is never a signal to start, the person sends it to you when it is to be done".

**Limits.**

| What | Limit | Source |
| --- | --- | --- |
| Columns | `backlog`, `todo`, `in_progress`, `in_review`, `done`, `dropped` | help, card |
| Title | at most 120 characters; a hint past 40; meant as a few words, "never a sentence" | binary `INBOX_CARD_TITLE_MAX = 120`, `INBOX_CARD_TITLE_HINT_AT = 40` |
| `say`, `you` | one line, at most 280 characters each | binary `INBOX_CARD_LINE_MAX = 280` |
| `you` | only in `in_review`, and required there | help: "Moving a card into in_review needs it; it is dropped when the card leaves, and refused elsewhere." |
| Links per card | 50 | binary `INBOX_CARD_LINKS_MAX = 50` |
| Idempotency key | 128 characters | binary `INBOX_CARD_KEY_MAX = 128` |
| Drop | needs `reason` from an agent | help, card |
| Project | a card or thread of another project is refused unless `project_path` names it | help: `card_other_project` |

**What the person sees.** Help, card: "The person reads the Board instead of asking each terminal where things are; each card shows how long ago anyone last wrote to it." `you` shows as "You: ..." in In review and opens the linked thread; `say` shows "on the opened card"; a drop shows "until they look, and they can restore it". Linked GitHub or GitLab PRs show their live state. The Board moves a card to done by itself once every `pr` merged, "but only while the person has the Board open".

## 7. Gathering questions

**`resolve_message` with `moved_to`.** Help: "Archive the thread a message belongs to for the person; use it only when nothing in it is left for them to read or answer, or when you moved its questions to another thread (`moved_to`)."

- Order of work: ask the questions again in the gathering thread first, then archive the old thread. Help, send_message: "When you gather questions from other threads into one thread, archive each old thread with resolve_message and moved_to instead of writing a withdrawal into it. Pass the person's answers on to the agents whose threads you archived this way."
- The target "must be an open thread of this project where you asked a question" and "that thread must hold a question your session asked there". The binary adds: the question must be newer than the old thread's open questions ("has no question from your session asked after this thread's open questions; ask them again there first"), and the target cannot be the same thread or in another project ("questions move only within a project").
- It needs the caller's session. Refused calls archive nothing ("Nothing was archived.").
- Effect for the person: "a link to it on the archived thread; nothing is written there, and it does not show as new."
- Effect for the other agent: the moved note of section 4. "If that thread's agent writes in it again later, it comes back to the person as any archived thread does."

**`supersedes`.** For "earlier questions of the thread this message lands in that no longer apply". Forms: `"<message id>/<key>"` for one, `"<message id>"` for every open question of that message. "With exactly one question in this message, it replaces them; otherwise they read "No longer applies"." A wrong id refuses the whole send (`invalid_supersedes`). It is for the caller's own questions ("Withdraw your own questions that are still open"). At most 100 ids (binary `INBOX_SUPERSEDES_MAX = 100`).

**`Replaces:`.** A line inside a question block: "this question replaces an earlier one of the same thread (send with `reply_to` into that thread). The old card then reads "Replaced", links to this one, and can no longer be answered". Several ids, separated by commas.

**`Stopped:`, `Holds up:`, `Stakes:`.**

- "`Stopped: <why>`: you cannot go on until this is answered. The person's list shows the thread first, under "Stopped on you"." Never `Stopped: no`.
- "`Holds up: <name>; <name>`: you go on, and these pieces of work wait. The list shows it under "Holding up work", the most held-up first."
- "`Stakes: <one sentence>`: what the choice affects, in product terms." and "Give one whenever you write `Stopped:` or `Holds up:`".

**How the person's list is ordered.**

- Priority is "the top of their list" (send_message `priority: true`; "It is theirs to change at any time."). Archiving a thread ends its priority (binary, `resolveThread`).
- Then the sections, in this order (binary, `packages/core/inbox-types.ts`, `INBOX_SECTIONS`): "Stopped on you", "Holding up work", "Waiting on you", "Tagged you", "New since you looked", "Sent", "Quiet".
- Which section: binary, `inboxUrgencyOf`: a `Stopped:` on any open question puts the thread in the first, else any `Holds up:` in the second, else "Waiting on you". An action item counts like a question.
- A thread with one open question stays in those sections until it is answered, replaced, superseded or moved. That is why the help asks agents to withdraw stale questions "so they stop keeping the thread at the top of the person's list".

## 8. Reviews for an orchestrator

| Way | Who opens it | Where the verdict comes back |
| --- | --- | --- |
| `submit_guide` with `review: true` | an Inbox call, in a thread | In that thread, as the person's reply, so as a wake. Help: "The verdict and their comments come back as their reply in this thread." |
| `plannotator` tool, `annotate` with `gate: true` | the `plannotator` tool of a Claude Code session | In the chat of that session, as a plugin turn headed `Plannotator: <subject> (pn-...)` with the outcome. Tool text: "The reviewer's feedback arrives later as a message in this conversation that names the same id". |
| `plannotator` tool, `review` (with `gate: true` a bare Approve is delivered too) | the same tool | The same: in the chat, not in a thread. `hooks/mod/delivery.ts:179-186`. |
| `plannotator annotate` or `review` from a shell | a CLI call | On the main loop the plugin turns it into the tool call above. Elsewhere it blocks and prints the result. |

- Without a gate, a plain Done, LGTM or Close starts no turn. `hooks/mod/delivery.ts:147-151`: "Done / LGTM / Close never start a turn (a log line instead)".
- The help draws the line: do not use the Inbox for "A sign-off on this plan, document or diff before you go on: use a Plannotator review (plan review, `plannotator annotate`, `plannotator review`)."
- `submit_guide` is "Code diffs only." A `walkthrough` "takes no verdict."

**Could a sub-agent open one?**

- `submit_guide`: yes, it has the Inbox tool. The verdict wakes the parent's main loop, since the identity is shared (see 5). The sub-agent is likely gone by then.
- The `plannotator` tool: yes, except `last`. `hooks/mod/register.ts:590-594`: "action "last" annotates the main session's last message and is not available to a subagent." The page opens from the session's folder and the decision is submitted to the main loop, not to the sub-agent.
- The CLI from a sub-agent's shell runs as written and blocks. `hooks/mod/take-over.ts:13-16`: "Main loop only: a subagent may run in its own cwd or worktree, while the mod launches in the session's cwd, so its `review` or `annotate notes.md` would open the wrong diff or file. A subagent's command runs for real."
- `plannotator sessions` lists the open review pages of the machine (one `review` page was open here, about 2.5 hours old).

## 9. Capabilities and settings an orchestrator depends on

**How an agent reads them.**

- `plannotator inbox capability` with no argument lists each one and its state. Read here on 2026-12-06: board on, checklist on, decision_mode on, routines off, code_review on, chapter_diagrams on, bro_mode on, float_drafts off, canvas on.
- A call tells too: `board_off` or `steps_off`, "and writes nothing".
- The action list of the tool, fixed at session start. Help, card: "while it is off the Inbox does not list `card`"; "Turned on, agents get `card` in their next session."
- `plannotator inbox status --json` says whether the Inbox runs and its version. Exit 0 running, 1 not running, 2 not answering.

**Rules.**

- Help, "When the person asks you to turn a capability on or off": "Turn one on or off when the person asks you to; not on your own initiative."
- The Inbox tool per host: on by default in Claude Code. Help, "Connecting other agents": "`PLANNOTATOR_INBOX_TOOL=1` or `0` turns it on or off everywhere, and config.json `inboxTool` takes `true`, `false` or one per host"; "the environment variable wins". Here `inboxTool` is absent from `config.json` and `PLANNOTATOR_INBOX_TOOL=1` is set in the session's shell.
- "A host decides once, at start", "So the tool appears in sessions started after that, never in one already running."
- Starting agents: `inboxLaunch` in `config.json` (`enabled`, `fullPermissions`, `model`, `settingsFile`, `scratchDir`, `startIn`); absent here, so the defaults hold (on, background).
- `config.json` key names seen here (names only): `inboxBoard`, `inboxSteps`, `inboxScheduledThreads`, `inboxCodeReview`, `inboxBro`, `inboxAgentStatus`, `inboxTailscale`, `inboxCapabilityFlips`, `inboxNotifications`, `inboxRows` and its companions, `inboxSidebar`, `inboxTextSize`, `experimental`, plus review and theme keys. No `inboxTool`, `inboxLaunch`, `inboxReminder`, `claudeCodeMod` or `agentTool` key.

**What the old plugin costs here.** The tool in a Claude Code session carries seven actions: `send_message`, `read_thread`, `search`, `resolve_message`, `submit_guide`, `get_guide_brief`, `card` (the schema loaded in this run; the plugin's list is `hooks/mod/inbox-contract.ts:18-27`). The 0.29.17 Inbox also has `steps`, `thread_pulls`, `snooze_thread` and `routine`. `steps` and `pulls` still work as fields of `send_message`, and all of them from a shell (`plannotator inbox steps`, `pulls`, `call`).

## 10. Limits and costs

**Sizes and counts.**

| What | Limit | Source |
| --- | --- | --- |
| Thread name | 1 to 120 characters, one line; unique among the open threads of a project | help, "Threads" |
| Subject | one line; cut at 120 characters when derived | help, send_message; binary `SUBJECT_MAX = 120` |
| Questions per round | "about 8 a round" | help, "Asking the reviewer questions" |
| `read_thread` | newest 6 messages in full, 30 as one line each; a body over 16.0 KB is cut; a prompt over 300 characters is cut; a list shows 20 threads by default | help, read_thread |
| `search` | 10 results by default, at most 50 | help, search |
| Checklist | "At most 12 steps, 80 characters per step and per note" | help, steps |
| Images in a body | "up to 10 MB and 50 megapixels" | help, send_message |
| One request | 128 MiB | `hooks/mod/inbox-contract.ts:419` |
| Review feedback inline | 12 KB, then a file to read | `hooks/mod/delivery.ts:45-46` |
| Snooze | within 366 days | help, snooze_thread |
| Card texts and links | see section 6 | |

**Timing.** Nothing in the help or the code is a rate limit. The clocks are:

- Live window 30 s; poll held up to 25 s; tick 1 s; a reply goes in after two idle ticks (`hooks/mod/inbox.ts:221-232`, `:662`).
- Auto send into a busy turn after 5 minutes (see 3).
- A reaction "reaches you about ten seconds later" (help).
- After an Inbox restart "connected sessions reconnect by themselves within seconds, and replies wait in the Inbox meanwhile" (help).

**Token cost of the tool.** Help, "Connecting yourself": Pi and OpenCode "send the tool with every request: about 16 KB, roughly 4,275 tokens each". In Claude Code the tool is deferred behind tool search (`hooks/mod/inbox-contract.ts:218-221`), so its schema costs tokens only after it is loaded, and its description is kept under 2,048 characters (`:145-147`). Every wake and every `read_thread` result lands in the session's context; the help suggests a script for many calls: "Each call's whole result stays in your context; a script keeps only what it prints."

**What a scripted run cannot do.**

- It is not woken. Help, "Connecting yourself": "In `claude -p` and other scripted runs you have the tool, but a reply does not wake the run: read the thread later with read_thread."
- From a shell that names no session, the caller is "nobody in particular: `read_thread` and `card list` show every thread and card in the project, and a reply cannot find you."
- "The JSON cannot name a session." A shell that carries two agents' sessions is refused with `session_ambiguous`, and a `--session` that is not the one the shell names with `session_mismatch`.

**Limits of identity over time.**

- `/clear` gives the process a new session id (`hooks/mod/register.ts:359-365`), so the threads of the old id are addressed to a session that has ended. `claude --resume` keeps the id.
- A session that is not running is not in `To`. The dialog then offers only start rows.
- Two processes on one session: one of them delivers, "the person's last process wins" (`hooks/mod/inbox.ts:43-48`).

## Shapes this allows

**A. One session, sub-agents as workers. All Inbox traffic goes through the orchestrator.**

- The person: opens New thread, picks the live orchestrator in `To` (not a start row), writes the idea, ticks Board.
- What arrives: a wake in the orchestrator, `Plannotator Inbox: <subject> (<id>)`, with the new-thread line and the board request. The orchestrator answers with `reply_to`, names the thread, makes a card, starts a sub-agent. Workers report to it; it asks the person in the thread of that explore. Reviews with `submit_guide` and `review: true` come back as wakes in the same thread.
- What breaks: the orchestrator must be running to be in `To`. Each reply is one turn in its context, so many lanes mean many wakes in one context. Workers cannot be told apart by the Inbox and cannot be woken; the orchestrator relays every answer. `/clear` cuts its threads off.

**B. Orchestrator plus lane sessions, with gathering.**

- The person: reads one gathering thread per round of decisions, and the Board.
- What arrives where: each lane is its own `claude` session with its own id, thread and wake. The orchestrator finds the lanes' open questions with `read_thread` and `asked_by: "anyone"`, asks them again in its own thread, then archives each lane thread with `resolve_message` and `moved_to`. The lane gets the moved note; the answer wakes the orchestrator.
- What breaks: nothing wakes the orchestrator for a question in a lane's thread, so it must look. Plannotator has no call to pass the answer on to the lane; that needs a channel outside Plannotator (evidence 03). `moved_to` works only inside one project. A lane that writes in its archived thread again brings it back to the person. No agent call starts the lane sessions through the Inbox; the orchestrator must start them itself, or the person does.

**C. The person addresses lanes directly; the orchestrator keeps the Board.**

- The person: starts each explore with a start row ("New Claude Code session in <project>"), or sends a Board card to a session, and answers each lane in its own thread. To bring the orchestrator in, they tag it with `@` or hand the thread over.
- What arrives where: each lane owns its thread, card and replies. The orchestrator sees the whole with `card list` and `read_thread` on `asked_by: "anyone"`, keeps the cards and initiatives current, and gets a wake only when tagged or handed a thread.
- What breaks: this is what the person has today, and it is not "singular". The orchestrator cannot tag, hand over or wake a lane. Whether it can write on the lanes' cards rests on the unexercised reading in section 6.

**A mix of A and C** is the nearest to the person's own picture: one live orchestrator addressed from the dialog for every new explore, sub-agents for short work, and a lane session only where the work is long enough to need its own context and its own thread.

## Not settled

- **When the dialog fills `To` with a start row by itself.** The window code takes a prefilled start (`focus: t||e.start||e.launch ? "message" : "to"`), but the rule that prefills it was not found. Check: with the orchestrator running, open New thread and look at `To` and its list.
- **Whether a send without `thread` or `reply_to` starts a new thread.** The 0.29.17 help says yes, the old plugin's tool text says it joins the session's open thread. Check: one such send and the `new_thread` field of its result.
- **Whether a second session can move or `say` on another session's card.** Read from the code, not run. Check: from a second session, `card say` on a test card, then `card list --anyone`.
- **What `CLAUDE_CODE_CHILD_SESSION` marks.** Seen as `1` in a sub-agent's shell of a session the Inbox started. Check: print it in the parent's own shell and in a session started by hand in a terminal.
- **What a `claude -p` child gets.** The help says it has the tool; the installed plugin returns before it registers anything in a non-interactive run. Check: run `claude -p` with a prompt that lists its tools.
- **The exact closing line of a wake on this machine.** The plugin (0.28.32) and the help (0.29.17) differ. Check: read the last line of the next real wake.
- **The order inside "Holding up work".** The help says "the most held-up first"; the server's list function sorts each section newest first. Check: two threads with different `Holds up:` counts.
- **Whether updating the plugin to 0.29.x changes the wake rules** (two idle ticks, one reply per turn, no batching). All wake timing here is from 0.28.32. Check: read `hooks/mod/inbox.ts` of the new plugin after an update.
- **Replies after `/clear`.** The binary has a way for a session to continue an older one (`packages/server/inbox-continuations.ts`), but the installed plugin sends no such field. Check after a plugin update.
