# Harness primitives for routing work to parallel subagents

Date: 2026-12-06

Scope: which primitives today's coding-agent harnesses give a skill for routing work to subagents in parallel, their documented limits, and the portable common ground. Primary sources only: vendor docs, vendor repos, and the installed CLIs on this machine. A point that no primary source confirmed is marked `not settled`.

## One-line answer

Every harness covered here except Pi now has a built-in "start a subagent with a fresh context and get a summary back" tool, and all of them read `SKILL.md` skills, but the agent-definition file, the tool name, the nesting depth, the wait model and the hooks all differ per harness, and the only cross-harness package standard (Agent Plugins 1.0.0) covers skills and MCP servers only. A portable chief-of-staff package can therefore share its skill text and its role briefs, and needs a per-harness shim for agent definitions, tool names and hooks.

## How to read the citations

Each claim carries a source key in square brackets. The keys resolve in [Sources](#sources) at the end, with the page URL and the date or version of the page. Vendor doc pages carry no page date unless noted, so their date is the fetch date, 2026-12-06. Local files are cited as `path:line`, relative to the root of this repo.

Installed CLIs on this machine, used as local ground truth: Claude Code 2.1.337, `agy` 1.5.24, `codex-cli` 0.174.0 (`claude --version`, `agy --version`, `codex --version`, run 2026-12-06).

## 1. Claude Code (main target)

Claude Code documents five ways to run work in parallel: subagents, agent view (background sessions), agent teams, projects (cloud threads) and dynamic workflows [CC-agents]. "In every approach the workers are Claude sessions" [CC-agents].

### 1.1 Subagent definitions

**Locations and priority** [CC-sub, "Choose the subagent scope"]:

| Priority | Location | Scope |
| --- | --- | --- |
| 1 | Managed settings (`.claude/agents/` in the managed settings directory) | Organization |
| 2 | `--agents` CLI flag (JSON; a file path only with `-p`, v2.1.281+) | One session |
| 3 | `.claude/agents/` (walked up from the working directory; scanned recursively) | Project |
| 4 | `$HOME/.claude/agents/` (scanned recursively) | User |
| 5 | Plugin `agents/` directory | Where the plugin is enabled |

- A subagent file is Markdown with YAML frontmatter; the body is the system prompt. Only `name` and `description` are required. An unknown field is ignored without an error [CC-sub, "Frontmatter reference"].
- Identity is the `name` field, not the file name. In a plugin, the identifier is `<plugin>:<name>`, and a subfolder of `agents/` becomes part of it (`my-plugin:review:security`) [CC-sub; CC-plug-comp, "Agents"].
- Project and user agent folders are watched; an edit takes effect within seconds without a restart [CC-sub, "Write subagent files"].

**Frontmatter fields** [CC-sub, "Frontmatter reference"]: `name`, `description`, `tools`, `disallowedTools`, `model` (`sonnet`, `opus`, `haiku`, `fable`, a full model ID, or `inherit`), `permissionMode`, `maxTurns`, `autoCompactWindow`, `skills` (full skill content is preloaded, up to 32 names), `mcpServers`, `hooks`, `memory` (`user`, `project`, `local`), `background`, `omitClaudeMd`, `effort` (`low` to `max`), `isolation` (`worktree`), `color`, `initialPrompt`, `experimental.cacheTtl`.

**Plugin agents are restricted.** In a plugin agent, `permissionMode`, `hooks`, `mcpServers` and `initialPrompt` are ignored. Supported: `name`, `description`, `model`, `effort`, `maxTurns`, `autoCompactWindow`, `tools`, `disallowedTools`, `skills`, `memory`, `background`, `omitClaudeMd`, `isolation` (only `worktree`), `color`, `experimental.cacheTtl`. A plugin ships its hooks in `hooks/hooks.json` and its MCP servers in `.mcp.json` instead, and those apply whenever the plugin is enabled, not only inside the subagent [CC-sub, note under "Choose the subagent scope"; CC-plug-comp, "Frontmatter fields in plugin agents"].

**How the main agent picks one.** "Claude automatically delegates tasks based on the task description in your request, the `description` field in subagent configurations, and current context." Phrases like "use proactively" in the description encourage delegation [CC-sub, "Understand automatic delegation"]. A person can also name the subagent in the prompt, @-mention it (`@agent-<name>`, or `@agent-<plugin>:<name>`), or run the whole session as it with `--agent` or the `agent` setting [CC-sub, "Invoke subagents explicitly"].

**Description budget.** When the combined descriptions of non-built-in subagents pass 15,000 tokens, Claude Code warns at startup; it still loads every subagent [CC-sub, intro and "Understand automatic delegation"].

**Built-in subagents**: Explore, Plan, general-purpose, `claude` (catch-all), statusline-setup, claude-code-guide, web-fetch. Explore and Plan start without CLAUDE.md files and without the git status snapshot [CC-sub, "Built-in subagents"].

### 1.2 The tool that starts a subagent

- The tool is `Agent`. "In version 2.1.63, the Task tool was renamed to Agent"; `Task(...)` still works as an alias in settings and agent definitions [CC-sub, "Restrict which subagents can be spawned"; CC-sdk-ts, "Agent"].
- Input parameters [CC-sdk-ts, `AgentInput`]: `description`, `prompt`, `subagent_type`, `model` (alias only), `effort`, `run_in_background`, `name`, `isolation` (`"worktree"` or `"remote"`), plus `team_name` and `mode`, both deprecated and ignored. What `isolation: "remote"` does is `not settled`: the pages read name the value but do not describe it.
- A call that omits `subagent_type` fails when the session has no `general-purpose` subagent [CC-sub, "Built-in subagents"].
- Starting a subagent does not prompt for permission; the subagent's own tool calls are checked as it runs [CC-tools, "Agent tool behavior"].

**Foreground and background.**

- "With nothing configured, a subagent other than `web-fetch` that Claude spawns from your main conversation starts in the background" [CC-sub, "Which subagents run in the background"].
- In an interactive terminal, VS Code or desktop session, Claude cannot wait for a subagent while fork mode is on. Fork mode is on by default from v2.1.302 (v2.1.232 in the interactive terminal). To let Claude wait, set `CLAUDE_CODE_FORK_SUBAGENT=0`. In `claude -p` and the Agent SDK, Claude can wait [CC-sub, "Which subagents run in the background", "Let Claude wait for a subagent", "Turn fork mode off"].
- "A background subagent's results reach Claude as a completion notification in a later turn" [CC-sub, "Tools, permissions, and results of background subagents"].
- A background subagent's permission prompts surface in the main session and name the subagent [CC-sub, "Run subagents in foreground or background"].
- The `background: true` frontmatter field keeps a subagent in the background even when Claude asks to wait [CC-sub, "Frontmatter reference"].

**Tools a subagent does not get.** Removed from every subagent, even when listed in `tools`: `AskUserQuestion`, `EnterPlanMode`, `ExitPlanMode` (unless `permissionMode: plan`), `Workflow`, `ScheduleWakeup`, `EndConversation`, `propose_skills`, `WaitForMcpServers`, and `Agent` at the depth limit. A background subagent keeps every MCP tool plus `Read`, `Grep`, `Glob`, `LSP`, `Bash`, `PowerShell`, `Edit`, `Write`, `NotebookEdit`, `WebFetch`, `WebSearch`, `TodoWrite`, `Skill`, `ToolSearch`, `EnterWorktree`, `ExitWorktree`, `Monitor`, `TaskStop`, `SendMessage`, `Artifact`, `REPL` and a few listing tools: "Don't rely on other built-in tools in a background subagent" [CC-sub, "Available tools"].

**How many at once.** "By default, at least 20 subagents can run at once in a session." At the limit the Agent tool fails with `Concurrent subagent limit reached`. `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` changes it (v2.1.217+). A `/subtask` fork and a resumed subagent take a slot without being blocked. Workflow agents and teammates follow their own limits. There is no limit on the total number spawned over a session [CC-sub, "Concurrent subagent limit"].

**Nesting.** "By default, a subagent can spawn subagents of its own, up to three layers below the main conversation." At the limit the `Agent` tool is withheld. `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` changes it; `1` turns nesting off. In an interactive session, a subagent that launches background subagents waits for them, so only the top-level summary returns. To stop one subagent from spawning, leave `Agent` out of its `tools`. The `Agent(type, ...)` allowlist applies only to an agent run as the main thread with `--agent`; inside a subagent definition the type list is ignored [CC-sub, "Let subagents spawn their own subagents", "Restrict which subagents can be spawned"].

**Fresh context against forked context.**

- A non-fork subagent starts with: its own system prompt (not the Claude Code system prompt), the delegation message Claude writes, the CLAUDE.md hierarchy (and `AGENTS.md` files loaded as project instructions), a git status snapshot, any preloaded skills, and a roster of named sibling agents. "It doesn't see your conversation history, the skills you've already invoked, or the files Claude has already read" [CC-sub, "What loads at startup"].
- A fork "inherits the entire conversation so far": same system prompt, tools, model and history, and it shares the parent's prompt cache, so it costs less than a fresh subagent for work that needs the same context. A person starts one with `/subtask`; Claude can start one itself while fork mode is on. A fork cannot spawn further forks [CC-sub, "Fork the current conversation", "How forks differ from other subagents"].

**How results come back.** Only the final result returns to the parent; the parent does not see intermediate tool calls [CC-tools, "Agent tool behavior"]. The completed output carries `agentId`, `content`, token and tool counts, and `worktreePath` and `worktreeBranch` when a worktree was used; a background launch returns `status: "async_launched"` with an `outputFile` [CC-sdk-ts, `AgentOutput`]. Claude Code scans each final report for instruction-shaped text and marks it as subagent output with no authority from the person [CC-sub, "Subagent output scanning"].

**Follow-up messages.** Claude uses `SendMessage` with the agent's ID or name in `to`. It resumes a finished subagent with its full history, in the background, without a new `Agent` call, and it does not require agent teams. A running subagent "treats messages from the agent that launched it as normal task direction, including mid-task course corrections". A message from an agent never counts as the person's approval. A subagent the person stopped does not auto-resume [CC-sub, "Resume subagents"]. Naming a subagent (the `name` parameter) is tied to agent teams: with agent teams enabled in an interactive session, a named subagent launches as a teammate instead [CC-sub, "Subagent names"].

**Worktree isolation.** `isolation: worktree` in frontmatter, or `isolation: "worktree"` on the Agent call, runs the subagent in a temporary git worktree. By default it branches from the repository's default branch, not the parent's `HEAD` (`worktree.baseRef: "head"` changes that). A worktree with no changes is removed when the subagent finishes; one with changes stays until a periodic sweep. The subagent takes its instruction files from the main conversation, not from its worktree [CC-sub, "Frontmatter reference"; CC-wt, "Isolate subagents with worktrees"].

### 1.3 Agent teams

- Status: "Agent teams are experimental and disabled by default", enabled with `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` [CC-teams].
- Shape: a lead (the main session), teammates (separate Claude Code instances), a shared task list, and a mailbox (a JSON file per agent under `$HOME/.claude/teams/{team-name}/inboxes/`) [CC-teams, "Architecture"].
- Difference from subagents: subagents return a result to the caller; teammates message each other directly, share a task list and self-claim tasks, with file locking on claims [CC-teams, "Compare with subagents", "Assign and claim tasks"].
- A teammate is launched by an `Agent` call that carries a `name` while agent teams are enabled; Claude may name subagents on its own, "so teams can form even when you didn't ask for one" [CC-teams, "How Claude starts agent teams"].
- A subagent definition can be reused as a teammate role, but only parts of it apply (`tools`, `model`, body; `skills` are not applied) [CC-teams, "Use subagent definitions for teammates"].
- Limits [CC-teams, "Limitations" and "Enable agent teams"]: no session resumption for in-process teammates; task status can lag; one team per session; no nested teams; the lead is fixed; no per-teammate permission mode at spawn; an in-process teammate's own subagents run in the foreground only; teammates are not spawned in `-p` or Agent SDK sessions; teammates are not isolated in worktrees [CC-agents].
- Size: "There's no hard limit on the number of teammates"; the docs advise 3 to 5 [CC-teams, "Choose an appropriate team size"].
- Cost: "Agent teams use approximately 7x more tokens than standard sessions when teammates run in plan mode" [CC-costs, "Manage agent team costs"].

### 1.4 Background sessions, agent view, cross-session messaging, cloud

- **Background sessions.** `claude --bg "<prompt>"` starts a full session with no terminal attached; `--agent <name> --bg` runs it as a defined subagent. `claude agents` opens agent view; `claude agents --json` lists sessions with a `state` of `working`, `blocked`, `done`, `failed` or `stopped`; `claude attach`, `logs`, `stop`, `respawn`, `rm` manage them. Agent view is a research preview [CC-view].
- **Isolation.** A background session moves into its own git worktree under `.claude/worktrees/` before it edits files, and commits and pushes its branch before finishing unless the person's instructions say otherwise [CC-view, "How file edits are isolated"].
- **Limits.** Sessions are local and stop if the machine shuts down; "running ten agents in parallel uses quota roughly ten times as fast as running one" [CC-view, "Limitations"].
- **Cross-session messaging.** Claude finds other sessions with `ListAgents` and sends plain text with `SendMessage` (v2.1.224+). It is on by default. Limits: plain text only, about a million characters per same-machine message, per-sender throttling, at most 50 queued messages. A background subagent does not keep `ListAgents` [CC-xsm; CC-sub, "Available tools"].
- **Cloud and scheduled.** Projects run parallel cloud sessions ("threads") from one conversation, in public beta [CC-agents]. Cloud scheduled tasks (formerly routines) run a session on a schedule, on an API call or on a GitHub event [CC-index]. Session-scoped scheduling uses `/loop` and the `CronCreate`, `CronList`, `CronDelete` tools [CC-tools]. Details of these three were not read for this note beyond those pages.

### 1.5 Dynamic workflows (deterministic orchestration)

- A dynamic workflow "is a JavaScript script that orchestrates many subagents at once"; a runtime executes it in the background. Script calls: `agent()`, `pipeline()`, `parallel()`, `phase()`, `log()`, and the `args` global. An `agent()` call can take a JSON `schema` for structured output [CC-wf].
- Saved to `.claude/workflows/` or `$HOME/.claude/workflows/` and run as `/<name>`. A plugin ships workflows in `workflows/` at its root, run as `/<plugin>:<name>` [CC-wf, "Save the workflow for reuse", "Distribute a workflow in a plugin"].
- Limits [CC-wf, "Behavior and limits"]: no mid-run user input; no filesystem or shell access from the script; no `import()`; up to 16 concurrent agents by default (`CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS`, 1 to 256); 1,000 `agent()` calls per run; 4,096 items per `parallel()` or `pipeline()` call. `Date.now()` and `Math.random()` throw, so a relaunch repeats the same calls.
- Availability: all paid plans, API access and the cloud providers; on Pro it is turned on in `/config`. `disableWorkflows` or `CLAUDE_CODE_DISABLE_WORKFLOWS=1` turns it off [CC-wf].
- The `Workflow` tool is removed from every subagent, so only the main conversation can start one [CC-sub, "Available tools"].
- `/batch` is a bundled skill that splits one change into 5 to 30 worktree-isolated subagents [CC-agents].

### 1.6 Skills and plugins

**Skill frontmatter** [CC-skills, "Frontmatter reference"]: `name`, `description`, `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context` (`fork`), `agent`, `background`, `hooks`, `paths`, `shell`, `metadata`, `license`, `compatibility`. All are optional.

- **Listing budget.** `description` plus `when_to_use` is cut at 1,536 characters in the listing; the whole listing is budgeted at 1% of the context window, and descriptions of the least-used skills are dropped first [CC-skills, "Frontmatter reference", "Skill descriptions are cut short"].
- **`context: fork`.** The skill runs in a new subagent of the type named in `agent` (default `general-purpose`), with the skill content as its prompt. Despite the name it does not inherit the conversation. It runs in the background by default; `background: false` waits [CC-skills, "Run skills in a subagent"].
- **Outside Claude Code** only six fields are allowed: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. Any other field makes a claude.ai upload or the Skills API fail with a hard error [CC-skills, "Using skill frontmatter outside Claude Code"].
- **Locations**: `$HOME/.claude/skills/`, `.claude/skills/` (also nested), a plugin's `skills/`, managed settings. A skill folder may be a symlink [CC-skills, "Choose where skills load"]. Claude Code does not read `.agents/skills/` [CC-mem, "When Claude Code reads AGENTS.md": "Not read: ... anything under a `.agents/` directory"].

**Plugin layout** [CC-plug-man, "Standard layout"]: `.claude-plugin/plugin.json` (optional; only `name` required), `skills/<name>/SKILL.md`, `commands/`, `agents/`, `hooks/hooks.json`, `.mcp.json`, `.lsp.json`, `output-styles/`, `workflows/`, `themes/`, `monitors/monitors.json`, `bin/`. A `CLAUDE.md` at the plugin root is not loaded.

- So one plugin can ship a router skill, its agent definitions, its hooks and a workflow script together.
- The manifest key `agents` takes a path or an array of paths to agent `.md` files (not directories) and "replaces the default `agents/` scan" [CC-plug-man, "Fields"]. This is the documented way to keep Claude Code agent files out of a root `agents/` folder that another harness also reads.
- Plugin hooks are registered when a session loads the plugin and fire from then on; they do not wait for one of the plugin's skills to run [CC-plug-comp, "When plugin hooks fire"].
- Whether Claude Code loads a root-level Agent Plugins `plugin.json` is `not settled`: the plugin pages read do not mention the Agent Plugins standard [CC-plug-load; CC-plug-man].

### 1.7 Hooks that matter for orchestration

| Event | Fires | What it can do | Source |
| --- | --- | --- | --- |
| `PreToolUse` (matcher `Agent`) | Before a tool call | Block the call. Tool names are the hook matcher strings [CC-tools, intro] | [CC-hooks, lifecycle table] |
| `PostToolUse` (matcher `Agent`) | After a foreground subagent returns | Add context to the parent session | [CC-hooks, "SubagentStop"] |
| `SubagentStart` | Spawn, resume, and each new message to an in-process teammate | Cannot block; can inject `additionalContext` into the subagent | [CC-hooks, "SubagentStart"] |
| `SubagentStop` | Subagent finished responding | `decision: "block"` with a reason keeps it running; input carries `agent_transcript_path` and `last_assistant_message` | [CC-hooks, "SubagentStop"] |
| `TaskCreated` | `TaskCreate` call | Exit 2 or `decision: "block"` deletes the task | [CC-hooks, "TaskCreated"] |
| `TaskCompleted` | Task marked complete, or a teammate ends its turn with open tasks | Exit 2 keeps the task open | [CC-hooks, "TaskCompleted"] |
| `TeammateIdle` | A teammate is about to go idle | Exit 2 keeps it working | [CC-hooks, "TeammateIdle"] |
| `Stop` | Claude finishes responding | Listed; its decision rules were not re-read for this note | [CC-hooks, lifecycle table] |
| `WorktreeCreate`, `WorktreeRemove` | A worktree is created for `--worktree`, `isolation: "worktree"` or a background session | Replaces default git behaviour | [CC-hooks, lifecycle table] |

- Matchers for `SubagentStart` and `SubagentStop` are agent type names; a plugin agent matches under its scoped name, anchored as `^my-plugin:reviewer$` [CC-hooks, "SubagentStart"].
- `TaskCreated` does not fire in a session without the Task tools [CC-hooks, "TaskCreated"].
- When a subagent reports through `SubagentHandback`, `last_assistant_message` is not the report; the report is the `message` input of that tool call [CC-hooks, "SubagentStop"].

### 1.8 Task-list tools

- `TaskCreate`, `TaskGet`, `TaskList`, `TaskUpdate` replace `TodoWrite`. They "are available by default only on Opus 4.7, Sonnet 4.6, Haiku 4.5, and earlier models"; on every other model they are left out unless the person opts in (`CLAUDE_CODE_ENABLE_TODO_TOOLS=1`, `--allowedTools TaskCreate`, or `--tools`). Background and cloud sessions get them on every model [CC-tools, "Task tool availability"].
- "A subagent has the task-tracking tools only when your session has them" [CC-tools, "Task-tracking tools in subagents and agent teams"]. A background subagent, which is the default, keeps `TodoWrite` but the Task tools are not in the list of tools it keeps [CC-sub, "Available tools"].
- The shared task list is an agent-teams feature: teammates keep `TaskCreate`, `TaskGet`, `TaskList`, `TaskUpdate` and the cron tools [CC-sub, "Available tools"; CC-teams].

### 1.9 Documented limits and costs

- **Context per subagent**: its own window, "sized by its own model, not the parent's" [CC-sub, "What loads at startup"]. Subagents auto-compact; `autoCompactWindow` can lower the threshold to 100,000 tokens or more [CC-sub, "Auto-compaction"].
- **Token cost**: each subagent "sends its own requests, which count toward the same usage limits as your main conversation" [CC-sub, intro]. No multiplier for plain subagents is documented; the only figure is the 7x for agent teams in plan mode [CC-costs].
- **Results cost context too**: "Running many subagents that each return detailed results can consume significant context" [CC-sub, "Run parallel research"].
- **What a non-fork subagent does not inherit**: the Claude Code system prompt, the conversation history, the skills already invoked, the files already read, the output style, the main conversation's auto memory [CC-sub, "What loads at startup"].
- **What it does inherit**: CLAUDE.md files (unless Explore, Plan or `omitClaudeMd`), the built-in and MCP tools of the main conversation (minus the removed ones), the person's permission rules, the extended-thinking configuration, and the ability to load any project, user or plugin skill through the `Skill` tool [CC-sub, "Available tools", "Preload skills into subagents", "Extended thinking in subagents"].
- **Permission mode**: when the main conversation is in `bypassPermissions`, `acceptEdits` or auto mode, the subagent runs in that mode and its own `permissionMode` is ignored [CC-sub, "Permission modes"].

## 2. OpenAI Codex CLI

The Codex docs now live on learn.chatgpt.com; `developers.openai.com/codex/llms.txt` points there [CX-index].

- **Status.** "Current Codex releases enable subagent workflows by default" in the desktop app, the CLI and the IDE extension [CX-sub, "Availability"]. The config reference calls `features.multi_agent` "stable; on by default" [CX-conf]. On this machine, `codex features list` (0.174.0) prints `multi_agent  deprecated  true` and `multi_agent_v2  stable  false`; what replaces the deprecated flag is `not settled`.
- **Start tools.** `spawn_agent`, `send_input`, `resume_agent`, `wait_agent`, `close_agent` [CX-conf, `features.multi_agent`].
- **Trigger.** Codex delegates "when you ask directly or when applicable `AGENTS.md` or skill instructions request it" [CX-sub, "Availability"]. So a skill can ask for delegation in its text.
- **Parallel and waiting.** "When many agents are running, Codex waits until all requested results are available, then returns a consolidated response" [CX-sub, "Orchestration and thread controls"]. `agents.max_concurrent_threads_per_session` caps open spawned threads; unset, "Codex chooses the default" (the default number is `not settled`) [CX-sub, "Global settings"].
- **Messaging.** The person or the main agent can steer a running subagent, stop it or close its thread; `/subagents` switches between threads in the CLI [CX-sub, "Managing subagents"].
- **Agent definitions.** One TOML file per agent in `.codex/agents/` or `$HOME/.codex/agents/`, with required `name`, `description`, `developer_instructions`, and optional `model`, `model_reasoning_effort`, feature switches and `skills.config`. Built-in agents: `default`, `worker`, `explorer` [CX-sub, "Custom agents"].
- **What a custom agent cannot change.** `sandbox_mode`, `approval_policy`, `model_provider` and `mcp_servers` do not override the parent; "Custom agent instructions can ask an agent to avoid edits, but they don't create a separate read-only sandbox" [CX-sub, "Approvals and sandbox controls", "Custom agent file schema"].
- **Nesting depth.** `not settled`: the subagents page and the config reference read for this note name no depth key.
- **Worktrees.** Documented per chat in the desktop app (`$CODEX_HOME/worktrees`, detached HEAD), not per subagent [CX-wt]. Per-subagent worktree isolation is `not settled` (not documented).
- **Shared task list.** None documented.
- **Hooks.** `SubagentStart` (matcher on `agent_type`; adds context; cannot stop the start) and `SubagentStop` (`decision: "block"` continues the subagent), beside `SessionStart`, `PreToolUse`, `PostToolUse`, `Stop` and others. Locations: `$HOME/.codex/hooks.json`, `.codex/hooks.json`, or `[hooks]` in `config.toml`. Non-managed hooks must be reviewed and trusted before they run [CX-hooks].
- **AGENTS.md.** Read from `$HOME/.codex/` and from the project root down to the working directory, one file per directory, 32 KiB combined by default (`project_doc_max_bytes`) [CX-agentsmd].
- **Skills.** Agent Skills format; read from `.agents/skills` in every directory from the working directory to the repo root, `$HOME/.agents/skills`, `/etc/codex/skills`. The initial list uses at most 2% of the context window. Optional `agents/openai.yaml` inside a skill folder holds UI metadata (`interface.display_name`, `short_description`), `policy.allow_implicit_invocation` and tool dependencies [CX-skills].
- **Plugins.** A root `plugin.json` in the Agent Plugins format with OpenAI settings under `extensions.com.openai`, or the fallback `.codex-plugin/plugin.json`; components `skills/`, `mcp.json`, hooks. "Lifecycle hooks are supported for plugins installed manually in Codex desktop", and a plugin with hooks is not eligible for the public directory. Marketplaces: `.agents/plugins/marketplace.json`, and the desktop app also reads a "legacy-compatible" `.claude-plugin/marketplace.json`. Custom agents are not listed as a plugin component [CX-plug].
- **Experimental.** The subagents page marks nothing as experimental. Proactive delegation without being asked is described only for "Ultra" in ChatGPT Work, not for the local CLI [CX-sub].

## 3. Google Antigravity (`agy`) and Gemini CLI

### 3.1 Antigravity

- **Start tool.** `invoke_subagent`, with an array of specs (`Prompt`, `Role`, `TypeName`, optional `Workspace`), so one call can start several subagents. Related tools: `define_subagent` (a transient agent for the session), `send_message` (`Recipient`, `Message`), `manage_subagents` (`list`, `kill`, `kill_all`) [AG-hooks, "Agent collaboration"; AG-sub].
- **Context.** A subagent does not inherit the parent's conversation history. Built-in types: `research`, `browser`, `self` (a clone of the caller) [AG-sub].
- **Background.** "Subagents run asynchronously in the background"; states are Running, Idle and Killed. An idle agent wakes on a message and keeps its context [AG-sub, "Subagent lifecycle and states"].
- **Workspace.** `inherit` (same workspace), `branch` (an isolated Git worktree) or `share` (a working copy sharing repository storage) [AG-sub; AG-wf].
- **Nesting.** "A maximum nesting depth of 10 levels" [AG-sub].
- **Concurrency cap.** `not settled`: no number is documented.
- **Messaging.** Agents message parents, children or peers by conversation ID; a person writes to a subagent with `@<name>` [AG-sub].
- **Agent definitions.** Markdown with YAML frontmatter in `.agents/agents/<name>.md` (or `<name>/agent.md`), `$HOME/.gemini/config/agents/`, or a plugin's `agents/`. Fields: `name`, `description`, `tools` (agy tool names such as `read_file`, `run_command`), `mainAgent`, `subagent`, `model` (`inherit`, `flash_lite`, `flash`, `pro`), `commandExecutionPolicy`, `mcpServers`, `skills`, `inheritMcp`, `inheritCustomizations`. Known issue: an unmapped tool name in `tools` "may cause the subagent process to hang" [AG-sub; AG-build, "Subagents"].
- **Orchestrators.** `/swarm` (preview; a coordinator, named workers and a verifier on one shared message board; idle workers use no tokens), `/boost` (paid plans), `/teamwork` (paid plans; milestone gates; a dedicated project directory) [AG-sub; AG-swarm].
- **Dynamic Workflows.** `/run-workflow`: the agent writes a Python script with `agent()`, `parallel()`, `pipeline()`, `phase()`, `log()`; agents return results that match a JSON Schema; `workspace="branch"` gives each agent a worktree. In `parallel()`, "if one item fails, the others are canceled" [AG-wf].
- **Agent manager.** `/agents` in the CLI lists agents with role, state and current step; the Antigravity App is "a graphical command center interface for monitoring and managing active background agents" [AG-sub; AG-index].
- **Hooks.** Six events: `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop`. There is no subagent start or stop event; a `PreToolUse` matcher on `invoke_subagent` is the nearest thing. A plugin ships hooks in `hooks.json` at its root. A non-zero exit is ignored (fail open); a gate must exit 0 with `{"decision": "deny"}` [AG-hooks; AG-build, "Lifecycle hooks"].
- **Skills.** `SKILL.md` with `name` (optional) and `description`; read from `.agents/skills/` (and parents up to the repo root), `$HOME/.gemini/config/skills/`, plugin `skills/`, and `$HOME/.agents/skills` (added in a recent CLI release). Budgets: 24,000 bytes of preloaded body, and a 20,000-token budget shared by skills, subagents, workflows and MCP tools [AG-skills; AG-changelog].
- **Plugins.** `plugin.json` at the root, or `.antigravity-plugin/plugin.json` "for multi-provider repositories that also ship `.claude-plugin/plugin.json`"; components `skills/`, `agents/`, `rules/`, `hooks.json`, `mcp_config.json`. `agy plugin validate` warns on files the loader ignores, such as `hooks/hooks.json` or `commands/` [AG-build].
- **Claude Code import.** `agy plugin import claude` converts a Claude Code plugin; the app's migration converts `$HOME/.claude/agents/*.md` by keeping the body, dropping `model` and `color`, and mapping tool names (`Read`, `Glob`, `Grep` to `read_file`; `Bash` to `run_command`, `manage_task`; and so on) [AG-mig].
- **Repo guide.** `AGENTS.md` and `GEMINI.md` are workspace rule files [AG-changelog, 1.5.23].

### 3.2 Gemini CLI

Gemini CLI still ships (v0.72.0 on 2026-12-02 [GM-rel]), while the Antigravity docs describe a migration path from it and call its extensions "legacy" [AG-gcli].

- **Status.** Subagents are marked as a preview feature in the docs index and in the extension reference [GM-docs].
- **Start.** Each subagent is exposed to the main agent as a tool; the policy docs name a unified `invoke_agent` tool. A person forces one with `@name` [GM-sub; GM-docs, policy engine].
- **Definitions.** `.gemini/agents/*.md` and `$HOME/.gemini/agents/*.md`, Markdown with frontmatter: `name`, `description`, `kind` (`local` or `remote`), `tools`, `mcpServers`, `model`, `temperature`, `max_turns` (default 30), `timeout_mins` (default 10). Remote subagents use the Agent2Agent protocol [GM-sub].
- **Nesting.** None: "subagents **cannot** call other subagents" [GM-sub, "Isolation and recursion protection"].
- **Parallel and background runs.** `not settled`: the subagents page says nothing on either.
- **Worktrees.** Experimental, per session, not per subagent (`experimental.worktrees`) [GM-docs, "Git Worktrees (experimental)"].
- **Hooks.** `BeforeTool`, `AfterTool`, `BeforeAgent`, `AfterAgent`, `BeforeModel`, `AfterModel`, `SessionStart`, `SessionEnd` and others; the changelog mentions a `SubagentStop` event mapping, whose behaviour is `not settled` [GM-docs, hooks reference and changelog].
- **Skills.** Agent Skills format; `.gemini/skills/` or `.agents/skills/`, `$HOME/.gemini/skills/` or `$HOME/.agents/skills/`; activation by the `activate_skill` tool with a consent prompt [GM-docs, "Agent Skills"].
- **Packaging.** Extensions (`gemini-extension.json`) bundle hooks, context files, skills (`skills/`), sub-agents (`agents/`), commands, policies and MCP servers [GM-docs, "Extension reference"].
- **Repo guide.** `GEMINI.md` by default; `AGENTS.md` only when `context.fileName` lists it [GM-docs, "Provide context with GEMINI.md files"].

## 4. OpenCode, Pi and Cursor

### 4.1 OpenCode (v2)

- **Definitions.** `.opencode/agents/<name>.md` or `$HOME/.config/opencode/agents/<name>.md`, Markdown with frontmatter (`description`, `mode`, `model`, `permissions`, `steps`, `hidden`, `color`), or an `agents` entry in `opencode.jsonc`. `mode` is `primary`, `subagent` or `all`; a new custom agent defaults to `primary` [OC-agents].
- **Start tool.** `subagent`, with the agent ID, a short `description` and a `prompt` [OC-tools].
- **Background only.** "Subagents always run in the background. The call returns immediately with a `sessionID`, and the parent receives a `<subagent>` message when the child goes idle" [OC-tools].
- **Follow-up.** Passing the `sessionID` continues the same child; "a follow-up to a running child joins its current run" [OC-tools].
- **Nesting.** "the default nesting depth is one"; the built-in `general` subagent "cannot launch more subagents" [OC-tools; OC-agents].
- **Control.** The parent's `subagent` permission rules decide which agents it may launch [OC-agents].
- **Skills.** `.opencode/skills`, and for compatibility `.claude/skills` and `.agents/skills` (project and global). Loaded by the `skill` tool. `disable-model-invocation` is honoured [OC-skills].
- **Packaging.** Plugins are JavaScript or TypeScript packages listed in `opencode.jsonc` or placed in `.opencode/plugins/`; they can add tools, hooks, commands and agents [OC-plugins].
- **Repo guide.** `AGENTS.md`, with `CLAUDE.md` as the fallback in a directory without one [OC-instr].
- `not settled`: a concurrency cap, worktree isolation for subagents, and hook events for subagent start and stop.

### 4.2 Pi

- **No built-in subagents.** "Pi ships with powerful defaults but skips features like sub-agents and plan mode" [PI-readme].
- **The example extension.** `examples/extensions/subagent/` registers a tool that runs each subagent as a separate `pi` process, with modes single, parallel ("max 8, 4 concurrent") and chain. Its agents are Markdown files with `name`, `description`, `tools`, `model` in `$HOME/.pi/agent/agents/` (project agents in `.pi/agents/` only on request) [PI-subagent].
- **Skills.** Pi "implements the Agent Skills specification"; reads its own skill folders plus `$HOME/.agents/skills/` and `.agents/skills/`; `allowed-tools` is parsed and ignored; forced with `/skill:name` [PI-skills].
- **Packaging.** Pi packages (npm or git) bundle `extensions/`, `skills/`, `prompts/`, `themes/` [PI-packages].
- **Repo guide.** `AGENTS.md` context files [PI-quick].
- Version read: v1.8.0, 2026-12-03; the repository `badlogic/pi-mono` now resolves to `earendil-works/pi` [PI-rel].

### 4.3 Cursor, now documented as Grok Build

On 2026-12-06, `https://cursor.com/docs` answers HTTP 308 to `https://docs.grok.com/build`. The docs there describe one product, Grok Build, with two surfaces: the **Agents Window** (the desktop app; downloads and release notes still on cursor.com) and the **Terminal UI** (the `grok` command), which "combines the best of the two CLIs, the Grok CLI and the Cursor CLI" [GB-index; GB-new]. The two surfaces read different folders.

- **Agents Window definitions.** `.cursor/agents/`, `$HOME/.cursor/agents/`, and for compatibility `.claude/agents/`, `$HOME/.claude/agents/`, `.grok/agents/`. Frontmatter: `name`, `description`, `model`, `readonly`, `is_background` [GB-aw-sub].
- **Terminal UI definitions.** `.grok/agents/` and `$HOME/.grok/agents/`; built-in types `general-purpose`, `explore`, `plan` [GB-tui-sub].
- **Start tool.** The Task tool; "Agent sends multiple Task tool calls in a single message, so subagents run simultaneously" [GB-aw-sub, "Parallel execution"].
- **Foreground and background.** Both exist; `is_background: true` runs without blocking the parent [GB-aw-sub].
- **Nesting.** "The main agent and its direct subagents can launch subagents, but a subagent launched by another subagent can't launch further ones" (since Grok Build 2.5) [GB-aw-sub, FAQ].
- **Isolation.** On request each subagent gets its own Git worktree or its own cloud VM; `/in-cloud` starts a cloud subagent [GB-aw-sub].
- **Messaging.** Agents in one session message each other (`steer` or `queue`); limits are 32,000 characters per message, 16 messages from agents to the main agent and 64 between all agents until the person writes again [GB-msg].
- **Workflows.** JavaScript modules in `.grok/workflows/<name>.js` with `host.agent(prompt, options).wait()`; an agent budget of 1 to 1,024 per run [GB-wf].
- **Fleet view.** The agent dashboard (`grok dashboard`) lists every session by state and can dispatch new agents into worktrees [GB-dash].
- **Hooks.** Agents Window: camelCase events including `subagentStart` and `subagentStop` in `.cursor/hooks.json`. Terminal UI: PascalCase events including `SubagentStart` and `SubagentStop` under `.grok/hooks/` [GB-aw-hooks; GB-tui-hooks].
- **Skills.** Agents Window reads `.agents/skills/`, `.cursor/skills/`, and for compatibility `.claude/skills/` and `.codex/skills/`. Terminal UI reads `.grok/skills/`, `$HOME/.grok/skills/` and `$HOME/.agents/skills/` [GB-aw-skills; GB-tui-skills].
- **Claude Code compatibility.** The Terminal UI "automatically reads Claude Code marketplaces, plugins, skills, MCPs, agents, hooks, and instruction files" [GB-tui-skills]. How faithfully it maps Claude Code agent frontmatter (`tools`, `model`) is `not settled`.
- **Plugins.** Agent Plugins (`plugin.json` at the root: skills, MCP) or Grok Build Plugins (`.cursor-plugin/plugin.json`: skills, MCP, rules, agents, commands, hooks) [GB-plug].
- **Repo guide.** `AGENTS.md`, `CLAUDE.md` and `.grok/rules/*.md` [GB-rules].

## 5. Cross-harness standards

- **Agent Skills** (agentskills.io). A skill is a folder with `SKILL.md`. Frontmatter: `name` (required; at most 64 characters; lowercase letters, digits and hyphens; must match the folder name), `description` (required; at most 1,024 characters), `license`, `compatibility`, `metadata`, `allowed-tools` (experimental). Optional folders `scripts/`, `references/`, `assets/` [AS-spec]. Every harness in this note documents support for this format.
- **AGENTS.md** (agents.md). A plain Markdown instructions file with no schema. The site lists Codex, Gemini CLI, opencode, Cursor and others as readers [AMD]. Claude Code reads it directly from v2.1.277, but only when no `CLAUDE.md` sits in the working directory or above it [CC-mem].
- **Agent Plugins** (agent-plugins.org). Version 1.0.0 is a package format with a root `plugin.json` and exactly two component types: `skills/` and `mcp.json`. The spec says other component types, "such as commands, hooks, agents, rules, and LSP servers: remain too client-specific for a stable portable contract" [AP-1.0]. Version 1.1.0 is a Working Draft in the spec repository; it adds a portable `hooks.json` with `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse` and `Stop`, and still no agents component [AP-1.1]. `agy plugin validate` already accepts 1.1.0 manifests [AG-changelog, 1.5.23]. The compatible-clients page lists VS Code, Cursor, GitHub Copilot, ChatGPT and Codex, Kiro and others; Claude Code was not in the part of the list read [AP-clients].
- **A shared format for agent definitions.** There is none. The de facto convergence is "a Markdown file with YAML frontmatter holding `name` and `description`, whose body is the system prompt": Claude Code, Antigravity, Gemini CLI, OpenCode, Grok Build and Pi's example extension all use it. Codex uses TOML. The fields beyond `name` and `description` differ: tool names (`Read` against `read_file`), model names (`sonnet` against `pro` against `provider/model`), and the mode switches (`subagent: true`, `mode: subagent`, `kind: local`, `is_background`).

## Comparison table

| | Claude Code | Codex CLI | Antigravity (`agy`) | Gemini CLI | OpenCode | Pi | Cursor / Grok Build |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Subagent definition file** | `.claude/agents/*.md`, `$HOME/.claude/agents/`, plugin `agents/` (Markdown + YAML) | `.codex/agents/*.toml`, `$HOME/.codex/agents/` (TOML) | `.agents/agents/*.md`, `$HOME/.gemini/config/agents/`, plugin `agents/` | `.gemini/agents/*.md`, `$HOME/.gemini/agents/`, extension `agents/` | `.opencode/agents/*.md`, `opencode.jsonc` | None built in; example extension reads `$HOME/.pi/agent/agents/*.md` | `.cursor/agents/` (Agents Window), `.grok/agents/` (Terminal UI); reads `.claude/agents/` |
| **Start tool** | `Agent` (alias `Task`) | `spawn_agent` | `invoke_subagent` | Agent as a tool; `invoke_agent` | `subagent` | Extension-defined | Task tool |
| **Parallel runs** | Yes; at least 20 at once by default | Yes; cap `agents.max_concurrent_threads_per_session`, default `not settled` | Yes; cap `not settled` | `not settled` | Yes (background children); cap `not settled` | Example extension: 8 tasks, 4 concurrent | Yes; cap `not settled` |
| **Background runs** | Default; Claude cannot wait in interactive sessions while fork mode is on | Main thread waits for all requested results | Always asynchronous | `not settled` | Always | Not built in | Foreground or background (`is_background`) |
| **Nesting** | 3 layers by default, configurable | `not settled` | 10 levels | None | Depth 1 by default | Not built in | Main agent and its direct subagents only |
| **Isolation by worktree** | Per subagent (`isolation: worktree`) and per background session | Per chat in the desktop app; per subagent `not settled` | Per subagent (`Workspace: branch`) | Per session, experimental | `not settled` | Not built in | Per subagent on request; per session (`grok -w`) |
| **Messaging a running agent** | `SendMessage` by ID or name | `send_input`; "steer a running subagent" | `send_message`; person uses `@name` | `not settled` | Follow-up with the `sessionID` joins the current run | Not built in | Agent messaging (`steer`, `queue`), with message budgets |
| **Shared task list** | Only in agent teams (experimental); Task tools off by default on newer models | None documented | Swarm message board (`/swarm`, preview) | None documented | None documented | None | None documented |
| **Hooks on agent start and stop** | `SubagentStart` (inject only), `SubagentStop` (can block) | `SubagentStart` (inject only), `SubagentStop` (can block) | None; `PreToolUse` on `invoke_subagent` | `SubagentStop` mapping mentioned; `not settled` | `not settled` | Extension code | `subagentStart`/`subagentStop` (Agents Window), `SubagentStart`/`SubagentStop` (Terminal UI) |
| **Skills format** | `SKILL.md`, Agent Skills plus many extra fields; `.claude/skills/` | Agent Skills; `.agents/skills/`; `agents/openai.yaml` | Agent Skills; `.agents/skills/` | Agent Skills; `.gemini/skills/` or `.agents/skills/` | Agent Skills; `.opencode/skills`, `.claude/skills`, `.agents/skills` | Agent Skills; `.agents/skills/` | Agent Skills; `.agents/skills/`, `.cursor/skills/`, `.grok/skills/` |
| **Plugin packaging** | `.claude-plugin/plugin.json`; `skills/`, `agents/`, `hooks/hooks.json`, `.mcp.json`, `workflows/` | Root `plugin.json` (Agent Plugins) or `.codex-plugin/plugin.json`; `skills/`, `mcp.json`, hooks; no agents | `plugin.json` or `.antigravity-plugin/plugin.json`; `skills/`, `agents/`, `rules/`, `hooks.json`, `mcp_config.json` | `gemini-extension.json`; `skills/`, `agents/`, hooks, commands | JS/TS packages; `.opencode/plugins/` | Pi packages: `extensions/`, `skills/`, `prompts/`, `themes/` | Root `plugin.json` (Agent Plugins) or `.cursor-plugin/plugin.json`; `skills/`, `agents/`, `hooks/hooks.json`, `mcp.json` |

Sources for each cell are the bullets of the harness's section above.

## Portable common ground

**What a package can rely on in every harness covered:**

1. **A `SKILL.md` skill with `name` and `description`**, kept inside the Agent Skills limits (name at most 64 characters and equal to the folder name, description at most 1,024 characters), with its reference files beside it [AS-spec]. Extra frontmatter keys are ignored by the Grok Build Terminal UI and only warned about by Pi [GB-tui-skills; PI-skills], and how Codex and `agy` treat them is `not settled`; they are a hard error on claude.ai uploads and the Skills API [CC-skills]. So a portable skill keeps to the six spec fields.
2. **The description as the routing signal.** Every harness shows the model only names and descriptions first and loads the body on demand, under a budget that drops or shortens descriptions when many skills are installed [CC-skills; CX-skills; AG-skills].
3. **A fresh-context subagent that takes one prompt and returns one final message.** Present in every harness except Pi. The brief must be self-contained, because no harness passes the parent's history to a non-fork subagent [CC-sub; CX-sub; AG-sub; OC-agents; GB-aw-sub].
4. **Delegation asked for in skill text.** Claude Code delegates on descriptions and on being asked; Codex delegates "when applicable `AGENTS.md` or skill instructions request it" [CC-sub; CX-sub]. So a router can be a skill that says, in words, "start one fresh sub-agent per item, in parallel, and wait for all reports".
5. **A repo guide in `AGENTS.md`**, read natively by Codex, Antigravity, OpenCode, Pi and Grok Build, by Claude Code when no `CLAUDE.md` is present, and by Gemini CLI when configured [CX-agentsmd; AG-changelog; OC-instr; PI-quick; GB-rules; CC-mem; GM-docs].
6. **Files on disk as the shared state.** No harness pair shares a task list or a mailbox, so a ledger file that the router writes and the subagents read is the only state that works everywhere. This is a design inference from the table, not a documented feature.

**What needs a per-harness shim:**

1. **Agent definitions.** No shared format. Claude Code, Antigravity, Gemini CLI and Grok Build all scan a plugin's root `agents/` folder, but with incompatible `tools` and `model` values, and Antigravity documents that an unknown tool name can hang the subagent [AG-sub]. A two-harness plugin must keep the Claude Code agent files out of the folder `agy` scans, for example by pointing the `agents` key of `.claude-plugin/plugin.json` at files in another folder [CC-plug-man]. The portable alternative is to ship no agent files at all and put each role's brief in the skill, started through the harness's general-purpose agent (`general-purpose`, `self`, `default`, `general`).
2. **Tool names.** `Agent`, `spawn_agent`, `invoke_subagent`, `subagent`, Task. The skill text names the role and lists each harness's tool beside it.
3. **Waiting.** Claude Code delivers results as later notifications by default; Codex waits for all requested results; Antigravity and OpenCode are always asynchronous. The router's text must not assume a blocking call.
4. **Nesting.** From none (Gemini CLI) to 10 (Antigravity). A portable router assumes depth one: workers start no agents.
5. **Worktree isolation.** A per-subagent parameter in Claude Code and Antigravity, on request in Grok Build, absent or unsettled elsewhere. A portable router gives each parallel worker its own files, or runs writers one at a time.
6. **Hooks.** Event names, blocking rules and file locations all differ; Antigravity has no subagent events. Agent Plugins 1.1.0 would standardize five events, none of them about subagents, and is still a draft [AP-1.1]. A portable design keeps its checks in the router's own steps and uses hooks only as an optional per-harness extra.
7. **Follow-up messages and shared task lists.** `SendMessage`, `send_input`, `send_message` and session IDs are all different, and the only shared task lists are experimental or preview features (agent teams, `/swarm`).
8. **Deterministic orchestration scripts.** Claude Code (JavaScript), Antigravity (Python) and Grok Build (JavaScript) each have a workflow runtime with a similar `agent()`/`parallel()`/`pipeline()` shape and no shared syntax.
9. **Plugin manifests.** One manifest per harness (`.claude-plugin/`, `.antigravity-plugin/`, `.codex-plugin/` or root `plugin.json`, `.cursor-plugin/`), all able to share one root `skills/` folder.

## What the idea-to-code repo supports today

- **Two harnesses.** "The plugin SHALL support Claude Code and the Google Antigravity CLI (`agy`)", each installing from the `stable` branch and listing skills as `idea-to-code:<skill>` (`openspec/specs/harness-support/spec.md:10`; `README.md:5`). Checked versions: Claude Code 2.1.331 and `agy` 1.5.24 (`README.md:34-35`).
- **Two manifests, one skill tree.** `.claude-plugin/plugin.json` with `.claude-plugin/marketplace.json`, and `.antigravity-plugin/plugin.json`, whose shared fields must be equal; a tree check fails on drift (`openspec/specs/harness-support/spec.md:22-31`; `README.md:363`). Both harnesses load the same root `skills/` folder.
- **No agent definitions, no hooks, no workflows.** The repo root has no `agents/`, `hooks/` or `workflows/` folder (directory listing, 2026-12-06). Note of 2026-12-08: since the change `compaction-hooks` the plugin ships three hooks for Claude Code, all for a compaction, in `hooks/compaction.py`, and none of them blocks an edit or a command; the repo root now has a `hooks/` folder. The spec forbids relying on a session-start hook in any harness (`openspec/specs/harness-support/spec.md:53`).
- **Tools named by role.** "Where the text names a tool, it SHALL name the tool of each supported harness, in parentheses", enforced by the tree check (`openspec/specs/harness-support/spec.md:45-50`). Example: "each writer is a **fresh** sub-agent with a clean context (in Claude Code the Agent tool, in agy `invoke_subagent`)" (`skills/slice-build/SKILL.md:12`).
- **No `$ARGUMENTS`.** A step command reads its input from the text typed after the command (`openspec/specs/harness-support/spec.md:34`).
- **Subagent use today.** Sequential foreground writers in the slice build (`skills/slice-build/SKILL.md:12`); one foreground review agent (`skills/code-review/SKILL.md:62`); a background research agent, several at once (`skills/research/SKILL.md:6`); three or more parallel design agents (`skills/codebase-design/DESIGN-IT-TWICE.md:21`). A sub-agent starts no other agent (`skills/research/SKILL.md:6`; `skills/code-review/SKILL.md:62`), so the repo already assumes nesting depth one. Note of 2026-12-14, with the lines of the skill files read at commit `d1e5087`: since the change `verify-passes-and-findings`, the foreground review agent of this item no longer stands as written: the code review starts two readers side by side in the foreground, one per brief, and waits for both (`skills/code-review/SKILL.md:94`), and a verify pass starts one mechanical sub-agent and one reader for each reading check side by side, in the foreground (`skills/slice-build/READERS.md:5`; `skills/verify/SKILL.md:49`). A sub-agent of the code review applies both briefs itself and starts no other agent (`skills/code-review/SKILL.md:94`), so the assumption of nesting depth one holds.
- **Codex metadata without Codex support.** Ten skills carry `agents/openai.yaml` with `interface.display_name` and `short_description` (for example `skills/research/agents/openai.yaml:1-3`). That file is Codex's optional skill metadata [CX-skills]; it sits inside a skill folder, so neither Claude Code nor `agy` reads it as an agent definition. The repo has no `.codex-plugin/` and no root `plugin.json`, and the spec does not name Codex.
- **Generated OpenSpec skills.** Kept in `.agents/skills/` with symlinks under `.claude/skills/` (`README.md:146`), which matches what each harness reads: `agy` reads `.agents/skills/` [AG-skills] and Claude Code reads `.claude/skills/` and follows symlinked skill folders [CC-skills].
- **Repo guide.** `AGENTS.md` for `agy`, with a one-line `CLAUDE.md` importing it for Claude Code (`README.md:142-145`).

## Open questions

1. **Foreground wording in existing skills.** `skills/slice-build/SKILL.md:12` and `skills/code-review/SKILL.md:62` say to start a sub-agent "in the foreground" and wait. With fork mode on by default (v2.1.302+), Claude cannot wait for a subagent in an interactive session, and the result arrives as a notification in a later turn [CC-sub]. Does the current text still produce the intended order on Claude Code 2.1.337, or does the new router (and those skills) need notification-based wording? Needs a run, not more reading.
2. **Agent files or no agent files.** Should the chief-of-staff package ship agent definitions at all? If yes: where do the Claude Code files live so that `agy plugin validate --strict` stays free of warnings (`openspec/specs/harness-support/spec.md:24-26`), given that `agy` also scans root `agents/`? Whether `agy` warns on an unknown top-level folder is `not settled`; `agy plugin validate --strict` on a trial tree would settle it.
3. **Plugin-scoped subagent names.** A plugin agent's type is `idea-to-code:<name>` [CC-plug-comp]. Does the router pass that scoped name as `subagent_type` reliably? Documented for hooks and @-mentions; the Agent call itself is `not settled`.
4. **Which Claude Code primitive is the router's main path**: plain `Agent` calls (20 at once, turn-by-turn judgement), a dynamic workflow shipped in `workflows/` (16 at once, deterministic, main conversation only, per-run approval), or agent teams (experimental, off by default)? The first is the only one with a counterpart in every harness.
5. **Task tools.** The Task tools are off by default on newer models and are not kept by background subagents [CC-tools; CC-sub]. Should the router's ledger be a file from the start?
6. **Is Codex a third target?** The repo already carries `agents/openai.yaml`, Codex reads a `.claude-plugin/marketplace.json` as a legacy marketplace in the desktop app, and it reads skills from `.agents/skills` [CX-plug; CX-skills]. Whether the Codex CLI installs this repo's plugin as it stands is `not settled`.
7. **Codex unknowns**: default concurrency cap, nesting depth, and what `multi_agent_v2` changes.
8. **Antigravity and Gemini CLI unknowns**: the `agy` concurrency cap; whether Gemini CLI runs subagents in parallel or in the background.
9. **Cursor's status.** The redirect of cursor.com/docs to Grok Build was observed today and is surprising enough to confirm by hand before the report names a Cursor target.
10. **`isolation: "remote"`** on the Agent tool, and whether Claude Code loads a root Agent Plugins `plugin.json`.

## Sources

All pages fetched 2026-12-06. Vendor doc pages carry no page date unless stated.

| Key | Source |
| --- | --- |
| CC-index | https://code.claude.com/docs/llms.txt |
| CC-agents | https://code.claude.com/docs/en/agents.md |
| CC-sub | https://code.claude.com/docs/en/sub-agents.md (names versions up to v2.1.319) |
| CC-tools | https://code.claude.com/docs/en/tools-reference.md |
| CC-sdk-ts | https://code.claude.com/docs/en/agent-sdk/typescript.md |
| CC-teams | https://code.claude.com/docs/en/agent-teams.md |
| CC-view | https://code.claude.com/docs/en/agent-view.md (version history up to v2.1.337) |
| CC-xsm | https://code.claude.com/docs/en/cross-session-messaging.md |
| CC-wf | https://code.claude.com/docs/en/workflows.md |
| CC-wt | https://code.claude.com/docs/en/worktrees.md |
| CC-costs | https://code.claude.com/docs/en/costs.md |
| CC-skills | https://code.claude.com/docs/en/skills.md |
| CC-hooks | https://code.claude.com/docs/en/hooks.md |
| CC-mem | https://code.claude.com/docs/en/memory.md |
| CC-plug-comp | https://code.claude.com/docs/en/plugins/components.md |
| CC-plug-man | https://code.claude.com/docs/en/plugins/manifest-reference.md |
| CC-plug-load | https://code.claude.com/docs/en/plugins/loading.md |
| CX-index | https://developers.openai.com/codex/llms.txt |
| CX-sub | https://learn.chatgpt.com/docs/agent-configuration/subagents.md |
| CX-conf | https://learn.chatgpt.com/docs/config-file/config-reference.md |
| CX-agentsmd | https://learn.chatgpt.com/docs/agent-configuration/agents-md.md |
| CX-skills | https://learn.chatgpt.com/docs/build-skills.md |
| CX-hooks | https://learn.chatgpt.com/docs/hooks.md |
| CX-wt | https://learn.chatgpt.com/docs/environments/git-worktrees.md |
| CX-plug | https://developers.openai.com/plugins/build/plugins.md |
| AG-index | https://antigravity.google/llms.txt |
| AG-sub | https://antigravity.google/docs/subagents.md |
| AG-swarm | https://antigravity.google/docs/swarm.md |
| AG-wf | https://antigravity.google/docs/dynamic-workflows.md |
| AG-skills | https://antigravity.google/docs/skills.md |
| AG-build | https://antigravity.google/docs/build-plugins.md |
| AG-hooks | https://antigravity.google/docs/hooks.md |
| AG-mig | https://antigravity.google/docs/migration/claude-code.md |
| AG-gcli | https://antigravity.google/docs/cli/gcli-migration.md |
| AG-changelog | Output of `agy changelog` on this machine, read from entry 1.5.25 downward, 2026-12-06. The `$HOME/.agents/skills` line sits in an entry older than 1.5.23 whose number was not recorded |
| GM-sub | https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/core/subagents.md (last commit to the file 2026-06-08) |
| GM-docs | https://geminicli.com/llms.txt (full docs in one file; states latest stable v0.71.0, released 2026-11-24) |
| GM-rel | https://api.github.com/repos/google-gemini/gemini-cli/releases/latest (v0.72.0, 2026-12-02) |
| OC-agents | https://opencode.ai/docs/agents.md (OpenCode v2) |
| OC-tools | https://opencode.ai/docs/tools.md |
| OC-skills | https://opencode.ai/docs/skills.md |
| OC-plugins | https://opencode.ai/docs/plugins.md |
| OC-instr | https://opencode.ai/docs/instructions.md |
| PI-readme | https://raw.githubusercontent.com/earendil-works/pi/main/packages/coding-agent/README.md |
| PI-subagent | https://raw.githubusercontent.com/earendil-works/pi/main/packages/coding-agent/examples/extensions/subagent/README.md |
| PI-skills | https://raw.githubusercontent.com/earendil-works/pi/main/packages/coding-agent/docs/skills.md |
| PI-packages | https://raw.githubusercontent.com/earendil-works/pi/main/packages/coding-agent/docs/packages.md |
| PI-quick | https://raw.githubusercontent.com/earendil-works/pi/main/packages/coding-agent/docs/quickstart.md |
| PI-rel | https://api.github.com/repos/badlogic/pi-mono/releases/latest (resolves to earendil-works/pi; v1.8.0, 2026-12-03) |
| GB-index | https://cursor.com/docs (HTTP 308 to https://docs.grok.com/build) and https://docs.grok.com/build.md |
| GB-new | https://docs.grok.com/build/whats-new.md |
| GB-aw-sub | https://docs.grok.com/build/agents-window/subagents.md |
| GB-tui-sub | https://docs.grok.com/build/features/subagents.md |
| GB-msg | https://docs.grok.com/build/features/agent-messaging.md (Grok Build 2.0 and later) |
| GB-wf | https://docs.grok.com/build/features/workflows.md |
| GB-dash | https://docs.grok.com/build/features/dashboard.md |
| GB-aw-hooks | https://docs.grok.com/build/agents-window/hooks.md |
| GB-tui-hooks | https://docs.grok.com/build/features/hooks.md |
| GB-aw-skills | https://docs.grok.com/build/agents-window/skills.md |
| GB-tui-skills | https://docs.grok.com/build/features/skills-plugins-marketplaces.md |
| GB-plug | https://docs.grok.com/build/agents-window/reference/plugins.md |
| GB-rules | https://docs.grok.com/build/features/project-rules.md |
| AS-spec | https://agentskills.io/specification.md |
| AMD | https://agents.md/ |
| AP-1.0 | https://agent-plugins.org/llms.txt (specification v1.0.0, sections 6, 7 and Design Decisions) |
| AP-1.1 | https://raw.githubusercontent.com/agentplugins/agent-plugins-spec/main/spec/1.1.0.md ("Status: Working Draft"; repository last commit 2026-12-05) |
| AP-clients | https://agent-plugins.org/compatible-clients |
