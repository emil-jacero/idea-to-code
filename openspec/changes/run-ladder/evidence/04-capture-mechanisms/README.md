# Capture mechanisms: how Plannotator interactions can reach the ledger

Research note, 2026-12-07. Versions on this computer: plannotator CLI 0.29.21, the Plannotator plugin for Claude Code 0.28.32, Claude Code 2.1.337, `agy` 1.5.25. The plugin is one minor version behind the CLI. Where that matters, the text says so.

Evidence words: **run** means I ran it here, in a scratch Inbox or over local files. **source** means I read it in the plugin source or in the text of the 0.29.21 binary. **docs** means official documentation or `--help`. **inferred** means a conclusion that no source states. `not settled` means no source settles it. "How the checks were run" and "Sources" are at the end.

## Answer

No single tap sees both directions. In Claude Code the Inbox tool is not an MCP server. The Plannotator plugin registers the tool inside Claude Code, answers each call itself, and submits the owner's reply as a prompt. In `agy` the Inbox is a real stdio MCP server, but the Inbox puts the reply into the conversation by another road. So a shim or a proxy around the MCP sees what the agent sends and what the agent reads. It never sees an answer, a comment, a reaction or a verdict on its own. The full record of every interaction, in both hosts, is the Inbox itself. The mechanism that covers everything is a pull from the Inbox, started by hooks so that no agent has to remember it.

## Recommendation

1. Build capture as a pull. One ledger command reads each thread of the run with `plannotator inbox call read_thread` and `format: "full"`, as no session, and records what is new.
2. Start that command from hooks that the plugin ships. In Claude Code: `UserPromptSubmit`, which fires on each reply that wakes the session, and `Stop`. In `agy`: `Stop`.
3. Do not build the MCP proxy. It gives half the record, it cannot stand in front of the plugin tool in Claude Code, and it adds a process to every Inbox call.
4. Keep the Inbox store on disk as a later, second source. Only it holds annotations as records and the history of each record. It is internal.
5. Fix `pull` before anything is built on it. It settles a ledger entry on a pick that the owner has saved and not yet sent (run, see "Pull after the fact").

## The mechanisms in one table

| Mechanism | Sees what the agent sent | Sees answers and notes | Sees comments, annotations, reactions, verdicts | Works in Claude Code | Works in agy | Survives a Plannotator release | Effort | Main risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A. Pull with `read_thread`, `format: "full"` | Yes: each message, its questions, its attachment list | Yes, as fields: `answer`, `note`, `state` | Comments and annotations as text in the reply body. Reaction and verdict as fields | Yes (run) | Yes: the same CLI, as no session (run for that case) | Best: a documented CLI with a format "for scripts" | Small: an extension of `ledger.py pull` | A read marks the reply as read. A read as the asking session cancels its wake |
| A. `export-decisions` and `search` | Questions only | Sent answers and notes | No | Yes (run) | Yes | Documented CLI | Small | Decisions only |
| B. Claude Code hook on the wake (`UserPromptSubmit`) | No | Yes, as the text of the reply | As text, when the reply arrives as a prompt. A "Send now" delivery: `not settled` | Yes, it fires (run, from transcripts) | No | Middle: the wake text is the plugin's and has changed | Small: one hook file, one script | It misses what does not arrive as a prompt |
| B. Claude Code hook on the tool (`PostToolUse`) | `not settled`, inferred no | No | No | `not settled` | No | Not relevant | Small | The plugin answers the call before the normal tool path |
| B. A mod of our own in the plugin (`tool.call`, `prompt.submit`) | Yes, when it sits above Plannotator's mod | Yes, as wake text | As text | Documented, not run | No | Depends on the mods API of Claude Code and on the tool name | Large: a JavaScript module, a new kind of part for this plugin | Order of mods. A hard dependency on Plannotator |
| B. `agy` hooks (`PostToolUse`, `Stop`) | Yes: tool name and arguments. No result | `not settled` | `not settled` | No | Yes for sends (docs, not run) | Does not depend on Plannotator | Small | No documented field for the result or for the reply |
| C. Proxy MCP server before `plannotator inbox mcp` | Yes: each call and its result | Only when the agent reads the thread through it | The same | No: there is no MCP entry to wrap | Yes for calls, identity kept (run). The reply does not pass it | The protocol is stable. The identity keys are Plannotator's | Middle: a process in the path of each call | Half the record. A broken proxy breaks the Inbox for the agent |
| C. A tool of our own that calls `plannotator inbox call` and logs | Yes, for what goes through it | No | No | Yes: identity and wake path kept (run) | Sends work. No wake: the shell names no session | Documented CLI | Small: `ask --via inbox` is this, for one question | Nothing makes agents use it |
| D. The Inbox store on disk | Yes | Yes, with each step: asked, picked, sent | Yes, as records and as text | Yes (run) | Yes | Weak: internal, one `v` field, a file was renamed before | Small to middle: a reader with a cursor | A silent change of format. It holds every project |
| E. The change feed `GET /api/inbox/events` | Yes | Yes | Yes, as records | Yes (run) | Yes | Weak: the window's own API | Small to middle | Internal. Needs the running Inbox and its port |
| E. `inbox connection`, coordinator `wait`, routines | No | No | No | No | No | Not relevant | Not relevant | Built for other jobs |
| F. The session transcript of Claude Code | Yes: tool input and result | Yes, as wake text | As text | Yes (run) | `not settled` | Does not depend on Plannotator. The transcript format is internal to Claude Code | Small to middle | Internal format. One file per session |

## How the Inbox tool and the wake work in Claude Code

This is the background for B and C. All of it is **source**, from the plugin cache at `<home>/.claude/plugins/cache/plannotator/plannotator/0.28.32/hooks/`, unless marked.

- **The tool is registered in process.** `hooks.json` line 3 names a hooks module: `"modules": ["./mod/register.ts"]`. Claude Code calls such a plugin a mod (docs: mods overview). `registerInboxTool` calls `$.tool.register(spec)` (`mod/register.ts:476-491`). Claude Code names such a tool `mcp__<plugin>__<name>` (docs: mods API, "Add a tool"). So the tool is `mcp__plannotator__plannotator_inbox`. It looks like an MCP tool. No MCP server stands behind it.
- **The plugin answers each call itself.** Its `tool.call` hook returns `{ result }` and does not call `next` (`mod/register.ts:598-605`). `InboxLink.callTool` fills `project_path`, `agent_session`, `agent_host` and `agent_name` (`mod/inbox.ts:540-547`, `mod/inbox-contract.ts:37`). It then posts `tools/call` to the Inbox at `http://127.0.0.1:<port>/mcp` (`mod/inbox.ts:315-322`, `565`).
- **The wake is a long poll and a submitted prompt.** A one second tick polls `POST /api/inbox/bridge/poll` with a bearer token from `inbox/inbox.json` (`mod/inbox.ts:23-30`, `736-772`). When the session is idle, the plugin submits the reply with `$.prompt.submit({ text })` (`mod/inbox.ts:892`, `mod/register.ts:180-182`). It then tells the Inbox `delivered` (`mod/inbox.ts:904-907`).
- **"Send now" takes another road.** While a turn runs, the reply goes in as a user row with `$.session.append` (`mod/register.ts:184-187`, `mod/inbox.ts:857-889`). That is not a prompt.
- **The session identity is the session id of Claude Code.** The plugin passes `$.session.id()` as `agent_session` (`mod/register.ts:369-376`). It also sets `PLANNOTATOR_SESSION_TAG=claude-code:<session id>` for each process that the session starts (`mod/register.ts:65-67`, `374`). The CLI reads that variable to name the caller (source: binary, `SESSION_VARIABLES` in `inbox_call_command`). The variable is set in the shell of a Bash tool call (run: names only).
- **No tool, no wake.** The link that polls exists only when the tool is registered: `this.inbox = session.inboxTools ? new InboxLink(...) : null` (`mod/controller.ts:364-383`). The switch `PLANNOTATOR_INBOX_TOOL=0` or `"inboxTool": false` removes both (`mod/enabled.ts:104-112`, `mod/register.ts:508`).
- **Each wake is in the session transcript** (run). It is a `user` record with `origin: {"kind": "plugin", "name": "plannotator"}` and `pluginPrompt.text`. The model reads it under the line "The plannotator plugin sent a message:".
- **Version skew, seen in practice** (run). The wakes in the transcript end with the closing line of the 0.28.32 plugin (`mod/inbox-contract.ts:779-783`). The 0.29.21 help describes another closing line ("Where replies go"). The 0.28.32 mod also stands down in a `-p` run (`mod/register.ts:401-405`), where the 0.29.21 help says the tool is there. So the plugin builds the wake text, and the help of the CLI does not describe it exactly.

## A. Pull after the fact

**Does it work:** yes. `plannotator inbox call read_thread '{"thread_id": "...", "format": "full"}'` prints one JSON value (docs: help, "Scripting the Inbox"). The help calls `format: "full"` the form "for scripts" (docs: help, read_thread).

**What it sees** (run, scratch Inbox):

- The agent's message: `body`, `subject`, `thread_name`, `attachments[]`, `idempotency_key`, and `questions[]` with `key`, `prompt`, `choices`, `recommendation`, `state`, `answer`, `picked_at`, `sent_reply_id`.
- The answer and the note: `answer.selected`, `answer.text`, `answer.note`, with `state: "sent"` after the owner's Send.
- The owner's reply as one message: `body`, `reply_to`, `read_by_agent`. The body holds the owner's words and the section "Answers to your questions".
- A reaction: `ack: {label, at, reaction: {emoji, label}}` on the agent's message.
- A verdict of a guided review: `review_verdict: {of, verdict, comments}` on the owner's reply. `verdict` is `approved` or `changes_requested`. The default format left this field out. Only `format: "full"` gave it.

**What it does not see as a field** (run): annotation records. I saved one comment on the text of a message and one annotation on an attached file, and sent both with a reply. Neither showed in the full read or in the default read. In real use their words are in the reply body, because the window writes them there. The store joins the composed answers and a `feedback` string into the body (source: binary, `sendReply`). In the owner's store, both annotation records that were sent point at a reply whose body holds feedback text (run: key names and booleans only). The note beside this one, `../03-interaction-data/README.md`, shows the headings of that text.

**What breaks:**

- **A read marks the reply.** The first `read_thread` of a thread, with `format: "full"` and as no session, wrote a `read_by_agent` mark on the owner's reply (run). A later read as no session adds no second mark (source: binary, `recordAgentRead`). What the owner's window shows for that mark is `not settled`.
- **A read as the asking session cancels the wake** (run). I sent a message as a made-up Claude Code session and replied to it. A read as no session left the reply in the session's wake queue, and the thread still listed `unread: true`. A read as the same session took the reply out of the queue. The plugin drops a reply that "an agent may have read through the tool meanwhile" (source: `mod/inbox.ts:834-841`). In Claude Code, `ledger.py pull` runs in a shell that names the session, so it reads as the session (source: `skills/ledger/ledger.py:454-475`, and the variable above).
- **`pull` settles on an unsent pick** (run). Before Send, the full read shows `state: "picked"`, an `answer`, and `sent_reply_id: null`. `answer_args` tests only that `answer` is not empty (source: `skills/ledger/ledger.py:547-566`). In the scratch Inbox, `ledger.py pull` settled the entry on such a pick, as `by: owner`. The owner can still change a pick before Send.
- **A long thread is large.** `read_thread` takes `after` with a cursor, to read only what is new (docs: help, read_thread). Whether `after` works with `format: "full"` is `not settled`.

**The two other read commands** (run):

- `plannotator inbox export-decisions --thread <id> --format md` printed a table and one block per decision: question, answer, note, and whether the recommendation was taken. It held no reply words, no comment and no reaction. It wrote no line to the store.
- `plannotator inbox call search` found an answer by its word. It did not find the words of an annotation. The help says it "writes nothing and marks nothing read" (docs: help, search). It gives one line per hit, not a record.

**How the pull finds its threads:** `read_thread` with no id lists the threads of a project. As no session it lists every thread of the project (docs: help, "Scripting the Inbox"). `ask --via inbox` names the thread after the run folder (source: `skills/ledger/ledger.py:494`). So a rule "one thread per run, named after the run" lets a pull find its threads with no record of message ids.

**Cost:** one CLI call per thread. A stopped Inbox starts in the background (docs: help, "How to reach it").

## B. Hooks

### Claude Code: can the plugin ship hooks

Yes. A plugin ships hooks in `hooks/hooks.json` at the plugin root, or under the `hooks` key of `.claude-plugin/plugin.json`. Hook commands can use `${CLAUDE_PLUGIN_ROOT}` (docs: plugin manifest reference, "Standard layout", "`hooks`", "Environment variables"). This repo ships none today: it has no `hooks/` folder, and `.claude-plugin/plugin.json` has no `hooks` key (source).

### Claude Code: a hook on the wake

**Does `UserPromptSubmit` fire for a prompt that the plugin submits:** yes (run). The hooks page lists three kinds of prompt that nobody typed, and a plugin's prompt is not among them (docs: hooks, "UserPromptSubmit"). Two other sources settle it:

- The type declarations of the mods API say of `prompt.submit`: "`next(e)` runs the hooks beneath and the UserPromptSubmit settings hooks, then it enters." They say of `$.prompt.submit`: "the same call the engine makes for a typed prompt". They list `plugin` as one origin of a prompt (docs: type declarations, lines 6139-6150, 4166-4179, 13985-14004 of the GitHub copy).
- The user settings on this computer run a command hook on each `UserPromptSubmit`. The session transcripts hold 13 results of that hook whose parent record is a prompt with origin `plugin`, name `plannotator`. Ten of those prompts are Inbox wakes. They are spread over 7 transcripts and Claude Code 2.1.332 to 2.1.337 (run: `<home>/.claude/projects/`, key names and counts only).

**What the hook gets:** the common fields (`session_id`, `transcript_path`, `cwd`) and `prompt` (docs: hooks, "UserPromptSubmit input"). The event has no matcher, so the hook must test the first line itself: `Plannotator Inbox: <title> (<reply id>)` (docs: help, "Where replies go"). Whether `prompt` holds the bare wake text or the text under the plugin's line is `not settled`. Both forms hold the reply.

**What it sees:** the reply as the agent sees it. That is the owner's words, the answers, the feedback on message text and the annotations on files (docs: help, "Where replies go"). A reaction arrives as a wake of its own (run: the bridge handed out a reply with `ack_of` and the line "The person reacted ... to your message"). A verdict arrives as the owner's reply. The bridge record of that reply held no verdict field (run), so the hook gets the verdict only as words.

**What it misses:**

- What the agent sent.
- A "Send now" delivery into a running turn. It is a `$.session.append` row, not a prompt (source: `mod/inbox.ts:857-889`). Whether any settings hook fires for it is `not settled`. Inferred: none.
- A reply that the agent read with `read_thread` before the wake.
- A run with no wake, such as `claude -p` (docs: help, "Connecting yourself").

**Cost:** the hook runs before every prompt, and Claude waits for it. The default limit is 30 seconds (docs: hooks, "UserPromptSubmit"). A slow capture belongs in an `async` hook.

### Claude Code: a hook on the tool

A `PostToolUse` hook matches a tool by name, and MCP tools match as `mcp__<server>__<tool>`. Its input holds `tool_input` and `tool_response` (docs: hooks, "PostToolUse input", "Match MCP tools"). For the Inbox tool, whether it fires is `not settled`. Three things point to no:

- The docs say that settings `PreToolUse` hooks run "after the last mod calls `next`", and that "a mod that answers `tool.call` without calling `next` keeps them from running" (docs: mods events, "Where settings hooks run in the order"). Plannotator's mod answers that way. The page does not name `PostToolUse`.
- The type declarations say only of an answer at `tool.run` that it is "a success PostToolUse sees" (lines 5879-5885). Plannotator answers at `tool.call`.
- A comment in the plugin says of its other tool: "No other hook or core runs for it" (source: `mod/register.ts:585-586`).

The transcripts do not settle it. They hold about 98 recorded `PostToolUse` hook results, and none names a Plannotator tool. But only 918 of about 161,000 recorded tool calls are Inbox calls, so none was to be expected (run).

### Claude Code: a mod of our own

A mod can observe a tool call before and after it runs: `const result = await next(e)` (docs: mods events, "Observe an event"). It hears `prompt.submit` for another plugin's prompt, with `e.origin` `{ kind: 'plugin', name }`: "a `$` call runs through every hook but the calling one" (docs: type declarations, lines 20645-20657 and 4166-4179).

- **It must sit above Plannotator's mod to see a send.** The first mod in the chain is the outermost. "Among the mods you install, a mod runs before the mods it lists under `dependencies`" (docs: mods events, "The order mods run in"). So the plugin would have to name Plannotator as a dependency. The order of two installed mods with no such line is `not settled`.
- **On a Team or Enterprise login,** a built-in guard can pass over some hooks of a mod that the user installed (docs: mods events, "Handle the settings hook events"; mods reference, "Telemetry"; the plugin source names the same guard at `mod/register.ts:24-29`).
- **Inferred, and not advised:** a mod could also hear the plugin's own HTTP calls, because each mods API call "is itself an event" (docs: mods API, "Reach files, processes, and the network"). That tap would see the bearer token of the bridge.

It is a JavaScript module, a kind of part that this plugin does not have, and it runs only in Claude Code.

### agy: hooks

`agy` has hooks, and a plugin can ship them (docs: Antigravity hooks page; Antigravity build-plugins page).

- **Where:** `.agents/hooks.json` in the workspace, `<home>/.gemini/config/hooks.json`, or `hooks.json` at the root of a plugin. This repo already has `.antigravity-plugin/plugin.json`, which `agy` reads first.
- **Events:** `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop`.
- **A send:** `PostToolUse` gets `toolCall` with `id`, `name` and `args`, and an `error`. The page lists no field for the result. The matcher for MCP tools is `call_mcp_tool|mcp_.*`. So a hook sees what the agent sent and not the message id that came back. What `args` holds for `call_mcp_tool` is `not settled`.
- **A reply:** the reply arrives "as a message from the system" (docs: help, "Where replies go"). No event is named for such a message. Every event carries `lastUserInput` and `transcriptPath`. Whether either shows the reply is `not settled`.

## C. A wrapper or shim around the MCP

### A proxy MCP server

**In `agy` it works for calls** (run). The Inbox entry is a stdio server in `<home>/.gemini/config/mcp_config.json`, with the command `plannotator inbox mcp` (docs: help, "Connecting other agents"; run: the entry is there). I put a logging proxy of about 50 lines before `plannotator inbox mcp` in a scratch Inbox and sent one message through it:

- The proxy logged the call with its arguments, and the result with the message id.
- The Inbox recorded the sender as host `antigravity` with the conversation id as the session. The stdio server takes that id from the `_meta` of the call: `antigravity.google/conversation_id` (source: binary, `antigravityConversationOfCall`). So a proxy keeps the identity when it passes `_meta` on unchanged.
- Plannotator has a setting for the command that it writes into an agent's MCP config: `inboxMcpCommand` in `config.json`, or `PLANNOTATOR_INBOX_MCP_COMMAND` (source: binary, `resolveInboxMcpCommand`). The help does not name it.

**The reply does not pass the proxy.** In `agy` the agent runs `plannotator inbox antigravity` once. That hands the conversation's agent API to the Inbox, and the Inbox then starts a turn with the reply (docs: `plannotator inbox antigravity --help`; help, "Where replies go"). In the scratch run the result of the send told the caller to run that command (run). The proxy logged nothing of the reply.

**In Claude Code there is nothing to wrap.** The tool is the plugin's own (see above). A proxy would be a second tool beside it. A server that a plugin bundles shows up as `mcp__plugin_<plugin>_<server>__<tool>` (docs: hooks, "Match MCP tools"). The help says the stdio server is "not needed with Plannotator's Claude Code plugin" (docs: help, "Connecting other agents"). The plugin tool cannot be turned off to force agents through the proxy, because that turns the wake off too (source: `mod/controller.ts:364-383`). Whether a send through the stdio server inside Claude Code keeps the wake is `not settled`. Inferred yes: the help says the stdio server takes "the session's own id when a Claude Code or Pi session started it".

### A tool of our own that calls the CLI

**In Claude Code it keeps the identity and the wake path** (run). I sent a message with `plannotator inbox call send_message` under `PLANNOTATOR_SESSION_TAG=claude-code:<a made-up id>`. The Inbox recorded the author as host `claude-code` with that session. After a reply, the bridge poll for that session handed the reply out. That poll is the one the plugin makes for its wake. The help says the same: such a call is "the same as your tool: your threads and cards, your name, the person's reply reaches you" (docs: help, "Scripting the Inbox"). `ledger.py ask --via inbox` is this tool for one question, and it logs the message id and the key (source: `skills/ledger/ledger.py:486-511`).

**In `agy` the send works and the wake is lost.** The CLI names a caller from a fixed list of variables, and none is for Antigravity (source: binary, `SESSION_VARIABLES`). The help says of a shell that names no session: "a reply cannot find you" (docs: help, "Scripting the Inbox"). So in `agy` a question that needs a wake must go through the MCP tool.

**Limit:** it logs only what goes through it. Summaries, guided reviews and files go through the agent's own tool today.

### What happens to the reply that does not pass the wrapper

It reaches the agent all the same, and the wrapper's log never holds it. In Claude Code the road is: Inbox store, bridge poll, plugin, `$.prompt.submit`, model. In `agy` it is: Inbox store, the agent API of the conversation, model. So a wrapper's log holds each question and no answer. The answers have to come from A, B, D, E or F.

## D. The Inbox store on disk

**Where and what** (source: binary, `packages/shared/inbox/schema.ts`; run: scratch store and key names of the owner's store): `<data dir>/inbox/projects/<project key>/` holds `messages.jsonl`, `questions.jsonl`, `annotations.jsonl`, `cards.jsonl`, `steps.jsonl` and `pulls.jsonl`. `<data dir>` is `PLANNOTATOR_DATA_DIR`, else `<home>/.plannotator`. Each line is `{v, seq, at, kind, id, record}`.

**What it sees** (run): everything, with history. Each change appends a full copy of the record. In the scratch store one question has three lines: asked, picked, sent. An annotation has two: made, sent. The agent's message got a new line for the reaction, and the reaction is also a note of its own with `ack_of`. Records hold fields that the read commands cut or leave out: `annotation` with `type`, `originalText` and `text`; `sent_reply_id`; `review_verdict`; `delivery`, the state of the wake.

**Stability, locking, versioning:**

- Every line seen has `v: 1`, in the scratch store and in the owner's store (run). The fields of a record carry no version of their own.
- The layout has changed before: the reader still handles a legacy `decisions.jsonl` beside `questions.jsonl` (source: binary, `JsonlInboxLog.read`).
- One Inbox server per data dir writes. It appends one line per change with `appendFileSync`. It expects torn lines: when a file does not end in a line break, the next write puts one first (source: binary, `JsonlInboxLog.append`). A reader gets no lock. A reader must skip a last line that does not parse.
- The help names the folder and says agents never edit these files (docs: help, "Data and removal"). It makes no promise to readers.

**What breaks:** a release can change the files with no notice. The folder holds every project and unsent drafts, so a reader must filter by project and thread and must not copy drafts.

## E. Extension points of Plannotator

- **A webhook:** none found. The help names none. The word stands in the help only in example text.
- **A change feed, internal** (source: binary, `eventStream`; run). `GET /api/inbox/events?once=1&cursor=<seq>` on the Inbox port answered a local request with no token. It returned each record that changed since the cursor: messages, questions and annotations, in full. Without `once=1` it is an event stream that stays open. It is what the window uses. It refuses a request from another origin. In the scratch run it wrote nothing to the store. No help text names it.
- **`plannotator inbox connection`** (docs: its `--help`). A JSON-lines connection for an agent plugin in another language. `--host` takes `pi`, `opencode`, `dsh`, `cline`, `openclaw` or `hermes`: not Claude Code, not Antigravity. "Each reply is handed out once", so a second listener would take replies away from the agent. It is not a tap.
- **The coordinator** (docs: `plannotator inbox coordinator --help`). `wait --any --json` blocks until an event such as `answered` or `person_wrote`, and prints one line. It works only for a chat that the owner made a coordinator, and for the threads that chat looks after. It is a signal, not a source.
- **Routines** (docs: `plannotator routine --help`). A saved prompt that an agent runs on a schedule. The owner must turn the feature on. It hands no interaction to another program.
- **`export-decisions`:** see A. The note beside this one reports that the HTML form embeds the decisions as JSON. Not checked here.

## F. The session transcript of Claude Code

**What it sees** (run, this session's transcript): 18 Inbox tool calls with their full input, 18 results with the message ids, and 7 wakes with their full text. So one file holds both directions for one session, as the agent saw them. A hook gets its path as `transcript_path` (docs: hooks, "UserPromptSubmit input").

**What breaks:** the format is internal to Claude Code. No source found promises it. It is one file per session, so a run with several sessions needs several files. A reply that no session was woken with is not in it. For `agy`, hooks get a `transcriptPath` (docs: Antigravity hooks page). Its format is `not settled`.

## The combination that covers everything with the least moving parts

One command and two small hook files.

1. **The source is the pull (A).** The command reads each thread of the run with `format: "full"` and records what is new: each message both ways, each question with its answer, note and state, each reply body, each reaction, each verdict. Three rules come from the checks above:
   - It reads as no session. In Claude Code that means it clears `PLANNOTATOR_SESSION_TAG` for its own call. Then no wake is cancelled (run: a pull from an environment like a Claude Code shell, with only that variable cleared, left the waiting reply in the queue).
   - It takes an answer only in `state: "sent"`.
   - It finds its threads by name: one thread per run, named after the run.
2. **The trigger in Claude Code is a hook pair in `hooks/hooks.json`.** `UserPromptSubmit` runs the command when the prompt starts with `Plannotator Inbox: `. `Stop` runs it once more, for what came in with "Send now" or was read by the agent.
3. **The trigger in `agy` is a `Stop` hook in `hooks.json`.** It runs the same command.

This covers both hosts with one code path. It needs no proxy, no mod and no reader of internal files. Comments and annotations come as text in the reply body, in the owner's own words and with the words they selected. That fits the record of the capture design: `words` and `about` (`docs/design/capture-system.md`, "One record per input").

What it does not give is annotations as records and the history of a pick. If a later step needs those, add the store (D) as a second reader. The proxy adds nothing that the pull does not have.

One limit is outside every mechanism here. A ledger entry is a question or a choice, with `type: decision` (`skills/grilling/LEDGER.md`). A comment, a reaction or a verdict has no place in that form yet.

## Not settled, and the check that would settle each

| Open point | Runnable check |
| --- | --- |
| Does `PostToolUse` fire for `mcp__plannotator__plannotator_inbox` | Add a `PostToolUse` hook with matcher `mcp__plannotator__.*` that appends its stdin to a file. Call the tool once with `get_guide_brief`, which sends nothing. Read the file |
| What does `prompt` hold in `UserPromptSubmit` for a wake | Add a `UserPromptSubmit` hook that appends its stdin to a file. Answer one scratch question. Read the file |
| Does any hook fire for a "Send now" delivery | The same hook. Press Send now while a turn runs |
| Order of two installed mods with no `dependencies` line | A two-line mod that logs `tool.call` for the Inbox tool. See whether it logs |
| Does a send through the stdio server inside Claude Code keep the wake | Register `plannotator inbox mcp` as an MCP server in a test session. Send through it. Reply. See whether the session wakes |
| Does any `agy` hook see the reply | `.agents/hooks.json` with `PreInvocation` and `Stop` hooks that dump their stdin. Reply from the Inbox. Look at `lastUserInput` and at the file behind `transcriptPath` |
| What does `toolCall.args` hold for `call_mcp_tool` in `agy`, and is there a result | A `PostToolUse` hook that dumps its stdin. One Inbox call |
| What does the owner's window show for a read mark with no session | A scratch Inbox with its window open. Read a reply as no session. Look at the thread |
| Does `after` work with `format: "full"` | One scratch call with both |
| Does the `agy` conversation still see `unread` after a pull, once its one wake was tried | Run for the case with a wake that was not yet delivered: `unread` stayed true. The case after a failed wake needs a real `agy` conversation |

## How the checks were run

- **Scratch Inbox.** As `openspec/changes/decision-log-tool/evidence/05-scratch-inbox-check/findings.md` describes: its own `PLANNOTATOR_DATA_DIR` and `HOME`, every call under `env -i`, `PLANNOTATOR_INBOX_CONNECT=0`, stopped at the end. The owner's Inbox kept its process, and no file of it holds a scratch message id (run).
- **The owner's part was played through the window's HTTP routes** on the scratch server: `POST /api/inbox/messages/<id>/picks`, `/reply`, `/ack`, `/annotations`, and `POST /api/inbox/annotations`. These routes are internal. In the real window the window also writes the feedback text into the reply. The scratch reply did not have that text.
- **The proxy check.** A stdio client, a logging proxy and `plannotator inbox mcp`, with the two Antigravity keys in `_meta` and a made-up conversation id.
- **Transcripts and the owner's store.** Read with `jq` for key names, counts and booleans only. No message text was printed or kept.
- **The binary.** `strings` of the 0.29.21 binary, searched for function names. It holds readable source with file names.
- **Raw output** is not kept in the repo: it holds local paths and ids.

## Sources

- `plannotator inbox --help` (0.29.21), sections "How to reach it", "Connecting yourself", "Tools", "Where replies go", "Connecting other agents", "Scripting the Inbox", "Commands and flags", "Data and removal". Also `--help` of `plannotator inbox call`, `inbox connection`, `inbox export-decisions`, `inbox antigravity`, `inbox coordinator` and `plannotator routine`.
- The Plannotator plugin 0.28.32: `<home>/.claude/plugins/cache/plannotator/plannotator/0.28.32/hooks/hooks.json` and `hooks/mod/register.ts`, `inbox.ts`, `inbox-contract.ts`, `controller.ts`, `enabled.ts`.
- Claude Code, hooks reference: <https://code.claude.com/docs/en/hooks>
- Claude Code, plugin manifest reference: <https://code.claude.com/docs/en/plugins-reference>
- Claude Code, mods: <https://code.claude.com/docs/en/plugins/mods/overview>, <https://code.claude.com/docs/en/plugins/mods/events>, <https://code.claude.com/docs/en/plugins/mods/api>, <https://code.claude.com/docs/en/plugins/mods/reference>
- Claude Code, type declarations of the mods API: <https://raw.githubusercontent.com/anthropics/claude-code/main/mods/types/claude-code.d.ts>, fetched 2026-12-07. Line numbers are of that copy. The mods reference says the copy can describe another version than the one installed.
- Antigravity, hooks: <https://antigravity.google/docs/hooks/?tab=cli>. Antigravity, build plugins: <https://antigravity.google/docs/build-plugins/>
- This repo: `skills/ledger/ledger.py`, `skills/ledger/SKILL.md`, `skills/grilling/LEDGER.md`, `docs/design/capture-system.md`, `openspec/changes/decision-log-tool/evidence/02-plannotator-answers/findings.md`, `openspec/changes/decision-log-tool/evidence/05-scratch-inbox-check/findings.md`.
