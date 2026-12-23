# Plannotator: how it starts agent sessions, and whether that can start a run in a sandbox

Sources: upstream `backnotprop/plannotator` at `main`, which when this note was committed (16:40 UTC on 2026-12-21) was commit `488a0fc656b3116ed0e81e1f89890371575cf074`, so each `L<n>` place is a line of the file at that commit (read-only via `gh api`), local `plannotator --help` and `plannotator inbox --help` (read-only). Nothing cloned, run, or changed. "Guide" means `docs/agent-guides/inbox-launch.md` unless named. Line numbers are of the raw upstream file.

## Summary

1. Plannotator starts agents itself. The Inbox has a "launch" engine: New message's "New Claude Code session" (and Pi, Codex, OpenCode, Mistral Vibe, Antigravity, and others), a reply to an ended session, a routine run, a coordinator's start, and `plannotator inbox agents start` all end in the same path.
2. For Claude Code the spawn is `claude --bg --name <thread name> --settings <file> [--model M] [--effort E]` run in the project folder. Claude's own background supervisor hosts the session. Thread and session are linked by a `launch` record on the thread's root message.
3. Model and effort are per launch (API `to.launch.model/.effort`, CLI `--model`/`--effort`). There is no stored default. Only the `claude` binary is found on PATH; there is no config key that swaps in a custom launcher script. Adding a launcher means a code change (a new `LaunchHost` file).
4. Starting a run on another linked computer works (the start is forwarded to that Inbox, which spawns there). The target must have `inboxLaunch.enabled` on and Claude Code 2.1.314 or newer. Tagging an agent does not spawn anything; it writes into an existing session.
5. Answer to the question: yes, the mechanism fits, but not through a plug-in point. The sandbox would have to run a Plannotator Inbox with launch enabled and a real `claude` (trusted folder, signed in, bypass consent if wanted), or the team would add a `LaunchHost` in Plannotator's code. Settled details are below; gaps are in section 7.

## 1. Every way a new agent session starts

Triggers, all in the same engine (`packages/server/inbox-launch.ts`):

- **New thread from compose.** To shows "New Claude Code session" with a project or a scratch folder. `docs/agent-guides/inbox-launch.md` L3 and "### The send" (L45). Route: `POST /api/inbox/messages` with `to: { launch: { agent, project_id | folder | scratch: true, model?, effort?, start_in? } }` (`docs/agent-guides/server-and-storage.md` row for `/api/inbox/messages` (`to.launch`), about L397).
- **CLI.** `plannotator inbox agents start "<message>" --project <p> --agent <a> [--model <m>] [--effort <e>] [--in <place>] [--name <n>] [--key <k>] [--computer <c>]`. Source: `apps/hook/server/inbox-cli/agents.ts` (verb `start`, about L174-216, posts `to: { launch }` to `messages`). `plannotator inbox agents message <agent> "<text>"` writes to an existing agent (about L226-250).
- **Reply to an ended session.** A reply can start a new session or respawn one. Guide "### Launching from a reply" (L67).
- **Routines.** "Each run starts the agent the way New message does" (`docs/agent-guides/inbox-routines.md` L5). A routine has an agent, folder and schedule. No model or effort field for routines was found in the guide (not settled).
- **Coordinator start.** A coordinator can start agents (`inbox-coordinator.md`, command `plannotator inbox coordinator start`/`create`). Experimental, off by default (`inbox-coordinator.md` L5).
- **Board card.** No spawn path found in `apps/hook/server/inbox-cli/board.ts` (it only names agents as authors). Not settled.
- **Tag an agent.** Does not spawn. `docs/agent-guides/inbox-machines.md` "Tag an agent on another computer" (about L185) writes into a session that already runs.
- **Button.** Compose's To button and the "Start Claude Code" composer action (guide, "### Model and effort", and "### Trusting a folder").

Harnesses with a host (`inbox-launch.md`, "### Who hosts the agent"): Claude Code (`inbox-launch-claude.ts`), Pi (`--mode rpc`), Oh My Pi, Codex (`codex app-server`), OpenCode 2 (`opencode2 serve`), Mistral Vibe (`vibe-acp`), Antigravity (`agy acp`), Muse Code, Grok Build, Kiro, Copilot CLI, Devin CLI, Droid (ACP table). Other places: Rex, T3 Code, Orca, Conductor cloud, and "Agents on boat" (a process on a boat machine). Guide "### Agents on boat" (about L543), "### Agents in Conductor's cloud" (L588).

Claude Code command line (`packages/server/inbox-launch-claude.ts` L613):
`claude --bg --name <name> --settings <per-launch file> [--model M --effort E] [--allow-dangerously-skip-permissions] [--permission-mode auto|bypassPermissions]`, run with cwd = the project folder (guide "### The send", step 3). Restart: `claude respawn <short>` re-applies `--model`, `--effort`, `--settings` (guide "### Model and effort"; `inbox-launch-claude.ts` L1060). Rex's start uses `claude --session-id <uuid> --name <thread> --settings … [model, effort …]`, and a restart uses `--resume <uuid>` (guide "### What an agent runs in" and "### Launching from a reply"; `inbox-launch-claude.ts` L992-996).

Machine and terminal: the process runs on the Inbox's own computer, in the background. "Open in Terminal" runs `claude attach <short>` through `osascript` (`inbox-launch-claude.ts` L1073-1074; `inbox-launch.ts` L2850-2851). A user can also use "Copy attach command" (`cd <folder> && claude attach <short>`, `inbox-launch-claude.ts` L223-226).

## 2. Interactive or headless

- Claude Code is started with `--bg`. The session has no terminal; `inbox-launch-claude.ts` header (L8-12) says Claude's supervisor keeps it alive and "the session connects through the mod's bridge poll". The Inbox's wake (the reply) reaches it through that poll (guide "### What a launched session is told", L63). So replies do wake the session, through the bridge, not through a terminal.
- A `--bg` session with a prompt at startup hangs: "A `--bg` session has no one at its terminal, so a prompt at startup is a hang" (guide "### Startup prompts", about L277-282).
- Pi, Codex, OpenCode, Vibe, and the ACP agents are processes the Inbox owns (guide "### Who hosts the agent": Pi "one `pi --mode rpc` process per session, owned by the Inbox"). Those are closer to a child process than Claude's supervisor.

## 3. Tying a session to its thread

- The launch record: `InboxLaunchRecord` (`id, agent, session_ref, folder, scratch, started_at, full_permissions, own_mode, bypass_available, error, deleted_at`, plus `model`, `effort`, `primary_agent`). It sits on the thread's root message as `launch` (guide "### The send", step 2, about L47-49). The id format was not checked.
- Session id: `--bg` ignores `--session-id`. The short id comes from stdout (`backgrounded · <8 hex> · <name>`), then the full id is read from `claude agents --json --all --cwd <folder>` by prefix (`inbox-launch-claude.ts` header L14-17, and the start code about L613-630). The record's `session_ref` is set, and `store.settleLaunch` rewrites the root's `to` to `{ host: "claude-code", session }` (`inbox-launch.ts`, `settleLaunch` call sites, e.g. about L1230).
- Thread-to-session env: the per-launch settings file's `env` carries `PLANNOTATOR_LAUNCH` and `PLANNOTATOR_LAUNCH_KEY` (guide "### The send" settings file paragraph, L51; the Envs paragraph L53 drops `PLANNOTATOR_*` names from the inherited env). Stored file: `<dataDir>/inbox/launch/<id>/settings.json`, mode 0600 (guide "### The send", step 3, L49).
- Session name: `--name` is the thread's name at start, else the subject (guide "### The send" step 3; `inbox-launch-claude.ts` L613). A later restart keeps the name (`--resume`, no `--name`). The guide does not describe renaming the Claude session when the thread is renamed. `rename_thread` (MCP) renames the thread. Whether the Claude session name changes too: not settled.
- UI discovery: `GET /api/inbox/sessions` carries a `launch` block while launch is on (`server-and-storage.md`, row for `/api/inbox/launch/…` and `/api/inbox/sessions`), with `agents`, `projects`, `scratch`, `start_in`. `GET /api/inbox/threads/:id` carries `run` and `attach_command`. List rows carry `run`. The `session_ref` on each launch record, read with its root message's thread, is the link from session to thread. Whether `plannotator inbox agents` lists the thread per agent was not checked (not settled).

## 4. Configurable spawn command, model, effort; custom launcher

- Model and effort per launch: `to.launch.model` and `.effort` (plain tokens, effort must be one the CLI lists, `422 validation_error` otherwise). Source: guide "### Model and effort", "The start" paragraph (about L235). The lists come from the installed CLI's `--help` (`parseClaudeChoices`) (guide "Where the lists come from", about L229).
- No stored default in Settings: "There is no stored default in Settings: someone who wants another model picks it here" (guide "### Model and effort", about L225-227). The remembered last pick is reused by a coordinator's start and a routine's run (`keepLastChoice`) (guide, "The remembered choice", about L235).
- Hand-set `inboxLaunch.model` is written to each launch's settings file (`docs/agent-guides/environment.md` L276).
- Config keys for `inboxLaunch` (`environment.md` L276): `enabled`, `fullPermissions`, `model`, `settingsFile`, `scratchDir`, `startIn` (`inbox` or `rex`). There is no key for the command, the binary path, the working directory, or a launcher script. The `claude` binary is found with `e.which("claude")` on PATH (`inbox-launch-claude.ts` L561, L867). The `--bg` command is hard-coded (L613).
- `inboxLaunch.settingsFile`: a Claude Code settings file whose keys are merged into every launch (guide "### Claude settings file", about L237-247). Use it to inject `env` such as a gateway, `apiKeyHelper`, or `ANTHROPIC_BASE_URL`. Verified only for plain `claude -p`, not through `--bg` (guide, "How it reaches a session").
- Custom launcher: no config path. Adding a new harness means a new file `packages/server/inbox-launch-<agent>.ts` implementing `LaunchHost` (`start`, `sessions`, `live`, `resume`, `stop`, `remove`, `terminal`, `permissions`, `close`, `processEnded`, and others), registered in `createInboxLaunch` (guide "### Who hosts the agent", "Adding an agent: one host file", about L30-40). That is a code change in Plannotator, not a setting. The engine's `terminal` seam is the attach command, not the start.

## 5. Starting on a linked machine

- Yes. Guide "### From another linked machine": the window on machine A posts `to.launch` through the forward to machine B's door; "B's Inbox starts the agent in B's folder, with B's Claude Code, B's trust and B's settings; the thread is B's." `launch.from: { machine, name }` is recorded. Stop, Try again, Trust folder and Delete are forwarded too.
- Requirements on B: `inboxLaunch.enabled` on (its own config, its own switch), which shows as `launch_from_machines: 1` in `health` (`docs/agent-guides/inbox-machines.md` L233, and the guide's "From another linked machine" paragraph). Off gives `404 launch_off`. Claude Code at 2.1.314 or newer for `--bg` (guide "### Who hosts the agent"; `inbox-launch-claude.ts` L63: `CLAUDE_LAUNCH_MIN_VERSION`).
- Window only: a start, stop or trust across machines is accepted only from a window on A (`403 window_only` otherwise) (guide "From another linked machine", "Only a press in a window"). A coordinator's start is the exception (sent over its own door route).
- Asleep B: the launch is held in A's outbox and starts once when B is back (guide, "B asleep").

## 6. Limits

- Platforms: launch is on by default on macOS and Linux, off on Windows (guide L5; "### Windows", about L519). Open in Terminal requires `osascript`, so macOS only (`inbox-launch.ts` L2851: "Open in Terminal is for macOS; copy the command instead."). Copy attach command works anywhere the `claude` CLI does.
- Terminals: none required. No tmux or iTerm dependency found for Claude. Open in Terminal uses `osascript` (macOS).
- Capabilities and switches: `plannotator inbox capability` lists and toggles: `board, checklist, decision_mode, routines, code_review, chapter_diagrams, float_drafts, canvas` (local help output). `plannotator inbox capabilities` does not exist ("Unknown inbox option: capabilities", local run). Launch itself is not a capability; it is `inboxLaunch.enabled` in `config.json` (environment.md L276). Routines have their own switch (`inboxScheduledThreads`, routines.md L11), off on Windows.
- Routine minimum spacing: 15 minutes (routines.md L39).
- Claude Code version floor: 2.1.314 for `--bg`; 2.1.287 for the mod (guide "### Who hosts the agent"; `inbox-launch-claude.ts` L63).
- Bypass (full permissions) needs the person's own recorded consent in their Claude settings; the Inbox never writes it (guide "### The send", about L92-93).
- Login shell read (`$SHELL -ilc`, 5 s) for the environment (guide "### The send", "Envs").

## 7. Gaps and risks for starting a run in a fresh sandbox

- Supervisor is shared. `claude --bg` uses Claude's own supervisor (`claude daemon run`). The Inbox never kills a claude call's process group so it does not kill that daemon (`inbox-launch-claude.ts` header L19-25). In a sandbox, each sandbox would get its own supervisor, which is what you want, but this has not been tested in a sandbox (not settled).
- Trust prompt hangs. An untrusted folder makes `--bg` refuse, and a startup prompt hangs the session. The Inbox can accept trust by writing `projects[<key>].hasTrustDialogAccepted` in Claude's global config (guide "### Trusting a folder", L268 area). A fresh sandbox needs that, or a pre-trusted folder.
- Sign-in and onboarding. "No launch setting settles these, and the session can hang on them: onboarding (`hasCompletedOnboarding`), Claude's own trust dialog..." (guide "### Startup prompts", about L282). The sandbox must have a signed-in Claude Code and a finished onboarding.
- Plugin must connect. A launched session that never connects is shown as "Started, but not connected to the Inbox. Is Plannotator's <connector> on in that folder?" (guide "### Who hosts the agent", `connector`). The Plannotator Claude Code plugin must be installed in the sandbox's Claude config.
- Model and effort are flags only, not in the settings file. An in-session `/model` is replaced by the launch's value on respawn (guide "### Model and effort").
- Name is fixed at start. The session name set by `--name` is not updated from later thread renames (not settled).
- Pluggable launcher is code-only. A sandbox-creating launcher needs a `LaunchHost` in Plannotator's code, or the sandbox must run an Inbox that already has launch on and a real `claude` on PATH. No config key does this.
- Identity of the thread: a run started on a linked machine lives on that machine's Inbox (guide "The send": "the thread is B's"). If each sandbox is its own Inbox, the hub sees threads through the link, and the thread's computer is the sandbox.
- Not settled: whether Board cards can start agents; routine model and effort fields; Linux "Open in Terminal" (the code is macOS-only per `inbox-launch.ts` L2851); Claude's behavior in a sandbox through `--bg` (the guide says the real-CLI smoke ran in a scratch HOME and avoided the person's own supervisor).

## Local checks

- `plannotator --help`: the command list includes `inbox`, `inbox call`, `inbox connection`, and no separate "spawn agent" command. The inbox section lists `inbox call [--session <id>] <action>` as the generic route.
- `plannotator inbox --help`: documents MCP, threads, questions and the `capability` switch; no launch subcommand. Launch is reached through `inbox call`, the messages route, or `inbox agents start` (in the inbox CLI, not in the top-level help text I read).
