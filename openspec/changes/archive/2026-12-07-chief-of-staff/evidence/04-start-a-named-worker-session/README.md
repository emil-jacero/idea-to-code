# 04: Start a named worker session

Checked on 2026-12-06 with Claude Code 2.1.337 on Linux.

## The two questions

1. Can a Claude Code session start a named background session (name of the form `<project>/<run>`) from its own shell?
2. Can a session turn Remote Control on by itself?

## One-line answers

1. **yes.** `claude --bg --name idea-to-code/check-start "<prompt>"`, run from a sub-agent's shell tool, started a background session; the name was stored with its slash intact and the session answered `ok`.
2. **not settled.** No documented way lets a running session turn Remote Control on for itself (`/remote-control` is a built-in command a person types). Remote Control can be on from the start through the launcher's `--remote-control` flag or the user-level `remoteControlAtStartup` setting, but the docs describe both for "interactive" sessions and never say whether either applies to a `--bg` session. This check was told not to turn Remote Control on, so that combination was not run.

## Part 1: lookup

Sources:

- Local: `claude --version`, `claude --help`, `claude agents --help`, `claude stop --help`, `claude rm --help`, `claude attach --help`, `claude logs --help`, `claude remote-control --help`.
- Docs index: https://code.claude.com/docs/llms.txt
- https://code.claude.com/docs/en/agent-view.md
- https://code.claude.com/docs/en/remote-control.md
- https://code.claude.com/docs/en/sessions.md
- https://code.claude.com/docs/en/cli-reference.md
- https://code.claude.com/docs/en/commands.md
- https://code.claude.com/docs/en/settings.md
- https://code.claude.com/docs/en/settings-reference.md
- https://code.claude.com/docs/en/env-vars.md
- https://code.claude.com/docs/en/cross-session-messaging.md

### 1.1 Session names

How a name is set:

- At start: `-n, --name <name>`. `claude --help`: "Set a display name for this session (shown in the prompt box, /resume picker, and terminal title). Also names a new cloud session."
- With `--bg`: agent-view.md, "Dispatch an agent from your shell": "Pass `--name` to set the session's display name in agent view instead of the auto-generated one", with the example `claude --bg --name "flaky-test-fix" "investigate the flaky SettingsChangeDetector test"`.
- Later: `/rename [name]` (commands.md), `Ctrl+R` in the session picker, or a rename from claude.ai, the Claude app or the desktop app (sessions.md, "Name your sessions").
- `/rename` can be sent to a working background session from agent view's peek panel and runs right away (agent-view.md: "`/model`, `/effort`, `/rename`, and `/usage` run right away"). That is a person typing in agent view, not a shell command.
- A name set with `/rename` on a background session survives a supervisor restart from v2.1.202 (agent-view.md release table).

Which characters a name may hold:

- No page gives a character set for `--name`.
- The only documented rule is on `/rename` (commands.md): "From every rename surface, including claude.ai and the desktop app, Claude Code replaces control and invisible characters in the new name with spaces and caps the name at 200 characters."
- A slash is neither allowed nor forbidden in the docs. No example uses one. Part 2 shows it is accepted and stored unchanged.
- One documented side effect of characters like `/`: cross-session-messaging.md says an `@` mention of "A name with a space or other characters outside letters, digits, hyphens, and underscores" must be typed in double quotes, such as `@"release notes"`. A name like `idea-to-code/feat-x` falls in that group.
- Lookups by name: `claude attach <id|name>` and `claude logs <id|name>` accept "Part of the session name" (local help; agent-view.md says this needs v2.1.290 or later and that `claude attach` opens by name only while the process runs). `claude stop <id>` and `claude rm <id>` take the id only. `claude --resume <name>` needs an exact match (sessions.md).

### 1.2 Remote Control

Documented ways to turn it on (remote-control.md, "Start a Remote Control session" and "Enable Remote Control for all sessions"):

| Way | Who does it | Notes |
| :- | :- | :- |
| `claude remote-control` (alias `claude rc`) | launcher, in a terminal | Server mode: no local interactive session; asks `Enable Remote Control? (y/n)` until the one-time confirmation is accepted; needs a trusted folder, and with no terminal exits with `Workspace not trusted` |
| `claude --remote-control [name]` (alias `--rc`) | launcher, at start | "Start an interactive session with Remote Control enabled (optionally named)" (`claude --help`) |
| `/remote-control [name]` (alias `/rc`) | the person, inside a session | "Until you accept Remote Control's one-time confirmation, a dialog appears before `/remote-control` connects." |
| `remoteControlAtStartup: true` in `$HOME/.claude/settings.json` or managed settings; same as `/config` "Enable Remote Control for all sessions" | the person, once | "Connect Remote Control automatically when each interactive session starts, instead of waiting for `/remote-control`." |
| Desktop app and VS Code toggles | the person | "Connect new sessions to Remote Control", "Enable Remote Control for all sessions" |

No environment variable turns it on. The related variables only shape or report it: `CLAUDE_REMOTE_CONTROL_SESSION_NAME_PREFIX` (prefix of auto-generated names) and `CLAUDE_CODE_BRIDGE_SESSION_ID` ("Set automatically in Bash tool and hook command subprocesses while the session has an active Remote Control connection", v2.1.199 or later). The second one is a way for a session to check from its own shell whether Remote Control is connected.

Deciding sentences:

- remote-control.md: "Remote Control only activates when you explicitly run `claude remote-control`, `claude --remote-control`, or `/remote-control`, unless auto-connect is turned on."
- remote-control.md: "To turn auto-connect on from a settings file instead, set `remoteControlAtStartup` to `true` in your user `$HOME/.claude/settings.json` or in managed settings. In project or local settings (`.claude/settings.json`, `.claude/settings.local.json`), Claude Code honors a `false` and turns auto-connect off for that repository. It ignores a `true`, so you can't use a checked-in file to turn on Remote Control for everyone who opens the repository."
- settings-reference.md, `remoteControlAtStartup`: "Per-session overrides: `--remote-control` turns Remote Control on for one session even when this key is `false`, and no flag turns it off for one session".
- remote-control.md: "With this setting on, each interactive Claude Code process registers one remote session."
- settings-reference.md, `disableRemoteControl`: "Claude Code then refuses `claude remote-control`, the `--remote-control` flag, auto-start, and the in-session toggle."

Can a session do it by itself, without the person?

- Mid-session: no documented way. `/remote-control` is a built-in command, not a skill (commands.md: "Most are built-in commands whose behavior is coded into the CLI"; only entries marked Skill are prompts handed to Claude), so the model cannot invoke it. Another session cannot push it either: cross-session-messaging.md, "Commands don't run: a command in the message's text, such as `/compact`, arrives as plain text. Claude Code never executes it."
- At start: the session that launches the worker can pass `--remote-control`, so the orchestrator can ask for it without the person, provided the person has accepted the one-time confirmation and the account is eligible.
- A session could also write `remoteControlAtStartup: true` into `$HOME/.claude/settings.json`, but that changes the person's user settings for every later session, so it is the person's decision, not something a session should do on its own.

Can a background session have it on from the start?

- Not documented. agent-view.md does not mention Remote Control at all. The Remote Control pages speak of "interactive" sessions. agent-view.md calls what `--bg` starts "the interactive session that `claude agents` attaches to", while `claude agents --json` and `/status` label it `background` and `background job`. The docs do not say which reading applies to `--remote-control` or `remoteControlAtStartup`.
- `--settings` is not named among the sources that may set `remoteControlAtStartup: true` (the docs name user settings and managed settings, and say project and local are ignored), so whether a `--settings` file can turn it on for one worker is also not documented.
- Observation from Part 2, not a stable interface: the transcript of the check session, started with no Remote Control flag and with `remoteControlAtStartup` unset in `$HOME/.claude/settings.json`, holds one record `"type":"remote_session_change","url":null`. That is consistent with Remote Control being off in that background session by default.
- Flag-parsing trap for the follow-up check: `--remote-control [name]` takes an optional value, so in `claude --bg --remote-control "prompt"` the prompt may be read as the Remote Control name. Give the name explicitly or put another flag between them.

What Remote Control needs (remote-control.md, "Requirements"):

- "Subscription: available on Pro, Max, Ultra, Team, and Enterprise plans. API keys are not supported. On Team and Enterprise, an Owner must first enable the Remote Control toggle in Claude Code admin settings."
- A claude.ai login with a full-scope token: tokens from `claude setup-token` or `CLAUDE_CODE_OAUTH_TOKEN` "can't establish Remote Control sessions". "Without an eligible login, `claude remote-control` exits with an error, while `claude --remote-control` starts an interactive session with Remote Control off."
- The Anthropic API directly: not on Amazon Bedrock, Google Cloud's Agent Platform or Microsoft Foundry, not with `ANTHROPIC_BASE_URL` pointing elsewhere, not through a Claude apps gateway.
- Feature-flag fetching on: unavailable with `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` or `CLAUDE_CODE_DISABLE_FEATURE_FLAGS` set.
- Not available to organizations with Zero Data Retention or the HIPAA configuration.
- Versions: no minimum is stated for the feature itself; side features carry their own (for example v2.1.283 for use with `DISABLE_TELEMETRY`, v2.1.200 for `claude remote-control --continue`).
- This machine: version 2.1.337; the session header in `claude logs` reads "Claude Ultra"; `$HOME/.claude.json` has `"hasUsedRemoteControl": true`.

What it exposes (remote-control.md, "Connection and security"):

- "Your local Claude Code session makes outbound HTTPS requests only and never opens inbound ports on your machine."
- "While Remote Control is connected, the session transcript, including your messages, Claude's responses, and tool activity, is stored on Anthropic servers."
- The connected device can steer the full local session (files, MCP servers, tools), answer permission prompts, change model and effort, and stop subagents.
- "Auto-connect signs in with your own claude.ai account, so a session it starts appears only in your own account's Claude apps and grants no one else access."
- "One remote session per interactive process", so one per worker.

How the name reaches Remote Control (remote-control.md, "Connect from another device"): "The remote session title is chosen in this order: 1. The name you passed to `--name`, `--remote-control`, or `/remote-control` 2. The title you set with `/rename` ..." So a worker named first with `--name` shows that name in the session list at claude.ai/code once Remote Control connects.

### 1.3 The Inbox-style start

- `claude --bg --name <name> "prompt"`: documented, with example and sample output (agent-view.md, "Dispatch an agent from your shell"). "The prompt is the positional argument, not a `-p` value."
- `--settings` together with `--bg`: no single example shows all three flags on one line. The parts are documented: `claude --help` lists `--settings <file-or-json>`; agent-view.md lists `--settings` among the "Configuration flags from the original launch" that "carry through to the backgrounded session", and says "A background session reads its settings from the directory it runs in, the same as if you had started `claude` there with the configuration flags it carried over." These flags persist when the supervisor restarts the session.
- What `--settings` can carry (cli-reference.md and settings.md):
  - "Path to a settings JSON file or an inline JSON string. Values you set here override the same keys in your `settings.json` files for this session, but most lists merge with theirs. Keys you omit keep their file-based values. The file must be a regular file no larger than 2 MiB."
  - "Claude Code applies it above your user, project, and local files and below managed settings. With `--settings`, you can't set `Managed` or `Global config` keys or some user settings keys, such as `prependPlugins`."
  - "`--settings` lasts one session and doesn't write to any file."
  - A file path must exist, else `Settings file not found`.
  - Limit for background sessions: acceptance of the bypass-permissions disclaimer in a `--settings` file does not count ("Background sessions count only user and managed settings").
- There is no top-level working-directory option: `claude --help` has no `--cwd` (only `claude agents --cwd <path>`, which filters the list). A background session starts "in your working directory", so the launcher must set the directory itself.
- Workspace trust applies: "Where no dialog can appear, such as in a script, the command exits with a `Workspace not trusted` error instead." (agent-view.md, v2.1.281 or later).

## Part 2: runnable check

1. `mktemp -d`
   - Output: `$HOME/.cache/claude-tmp/tmp.Cm5cRc1Afk`
2. `env -C $HOME/.cache/claude-tmp/tmp.Cm5cRc1Afk claude --bg --name idea-to-code/check-start "Reply with the single word ok and then stop. Do nothing else."`
   - `claude` has no cwd option, so `env -C` set the directory in one plain command.
   - Output:
     ```text
     backgrounded · b442a254 · idea-to-code/check-start
       claude agents             list sessions
       claude attach b442a254    open in this terminal
       claude logs b442a254      show recent output
       claude stop b442a254      stop this session
     ```
   - No `Starting background service…` line, so the supervisor was already running. No `Workspace not trusted` error, although the folder was new (see "Left behind").
3. `claude agents --json --cwd $HOME/.cache/claude-tmp/tmp.Cm5cRc1Afk` (first read)
   - `"id": "b442a254"`, `"cwd": "$HOME/.cache/claude-tmp/tmp.Cm5cRc1Afk"`, `"kind": "background"`, `"sessionId": "b442a254-5fb8-4037-aa7b-ad9f7031364a"`, `"name": "idea-to-code/check-start"`, `"status": "busy"`, `"state": "working"`
4. `claude agents --json --all --cwd $HOME/.cache/claude-tmp/tmp.Cm5cRc1Afk` (second read, a few seconds later)
   - Same row, now `"status": "idle"`, `"state": "done"`. The name is stored as `idea-to-code/check-start`: the slash is kept.
5. `claude logs b442a254`
   - The output is raw terminal output with escape codes, not plain text. The lines that matter, with the codes removed:
     ```text
     Claude Code v2.1.337
     Opus 5.5 with high effort · Claude Ultra
     $HOME/.cache/claude-tmp/tmp.Cm5cRc1Afk
     ❯ Reply with the single word ok and then stop. Do nothing else.
     ● ok
     ... idea-to-code/check-start ...   (name shown on the prompt bar)
     ⏵⏵ auto mode on
     (running UserPromptSubmit hook · 0s)
     ✻ Sautéed for 3s · done 20:31
     ```
   - The session replied `ok`. It ran with the user's own settings: auto mode on, and the user's UserPromptSubmit hook ran.
6. `claude stop b442a254`
   - Output: `stopped b442a254`
7. `claude rm b442a254`
   - Output: `removed b442a254`
8. `claude agents --json --all --cwd $HOME/.cache/claude-tmp/tmp.Cm5cRc1Afk`
   - Output: `[]`. The session is gone from the list.

Nothing was refused by the guard or by Claude Code.

## Left behind on the machine

- `$HOME/.claude/projects/-var-home-emil--cache-claude-tmp-tmp-Cm5cRc1Afk/`: the transcript `b442a254-5fb8-4037-aa7b-ad9f7031364a.jsonl` (348,899 bytes) and an empty `memory/` folder. `claude rm` keeps the conversation by design ("Its conversation is kept: `claude --resume` lists it"). `claude purge <path>` would delete it; not run.
- One project entry in `$HOME/.claude.json` for `$HOME/.cache/claude-tmp/tmp.Cm5cRc1Afk` (it records `"hasTrustDialogAccepted": false` and the cost of the one turn, about 0.14). The start was still not refused for trust; why was not looked into.
- Removed: the throwaway folder itself (`rmdir`, it was empty); `$HOME/.claude/jobs/b442a254` no longer exists.
- No worktree, no git change, no Remote Control session.
- Seven docs pages were downloaded to `/tmp/claude-1000/` for searching and deleted afterwards. The harness kept its own copies of three large command outputs in this session's `tool-results` folder.

## What a follow-up check would have to settle

- Run `claude --bg --name <project>/<run> --remote-control <name> "<prompt>"` (and, separately, a `--settings` file with `remoteControlAtStartup: true`) in a trusted folder, then have the worker print `CLAUDE_CODE_BRIDGE_SESSION_ID` from its Bash tool, or look for the session at claude.ai/code. That shows whether a background session can have Remote Control on from the start, and with which of the two switches.
- Start one worker in a folder that was never trusted, to see when `Workspace not trusted` appears for a session-started `--bg`.
