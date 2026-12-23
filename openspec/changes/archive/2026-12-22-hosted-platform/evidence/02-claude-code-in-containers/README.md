# Claude Code in containers on Kubernetes: evidence

Summary (5 lines)
1. Install is official and simple (native installer, npm, or a devcontainer feature), but the official container guidance is for a non-root user in an isolated environment, and `--dangerously-skip-permissions` is refused as root.
2. A Pro/Max subscription can run unattended via `claude setup-token` (a one-year `CLAUDE_CODE_OAUTH_TOKEN`), but that token cannot start Remote Control; Remote Control needs an interactive claude.ai login whose stored credential expires.
3. Headless use is first class (`claude -p`, `stream-json` in and out, `--resume`, transcripts on disk); the Agent SDK docs point to API-key auth, and Anthropic does not allow third-party products to offer claude.ai login "unless previously approved".
4. Reaching a running session: Remote Control (outbound-only, server mode, subscription login), channels (an MCP plugin that pushes events into a running session, research preview, needs Bun), and background sessions (`claude --bg`, run by a supervisor without a terminal). Cloud sessions and self-hosted environments are the Anthropic-run and Kubernetes-run alternatives; self-hosting is Team/Enterprise only.
5. Not settled: whether a subscription login may be used by an owner-run pod with no third-party product in the loop, whether Bash sandboxing works inside an unprivileged pod, and how the Plannotator Inbox reply path maps onto any documented Claude Code injection point.

Scope and method: docs fetched from code.claude.com/docs (pages cited below, fetched 2026-12-21). Not checked: anthropics/claude-code GitHub issues and CHANGELOG, the devcontainer folder files themselves (only the docs page describing them), and the Agent SDK quickstart auth section. Claude Code was not installed or run.

---

## 1. Install in a container

- Native installer (recommended): `curl -fsSL https://claude.ai/install.sh | bash`. Native installs auto-update in the background. Source: https://code.claude.com/docs/en/setup
- npm: `npm install -g @anthropic-ai/claude-code@latest`, Node.js 18 or later, do not use `sudo`. The npm package installs the same native binary through a per-platform optional dependency. Supported platforms: darwin-arm64/x64, linux-x64, linux-arm64, linux-x64-musl, linux-arm64-musl, win32-x64/arm64. Source: https://code.claude.com/docs/en/setup
- Linux system requirements: Ubuntu 20.04+, Debian 10+, Alpine 3.19+, 4 GB+ RAM, Git optional. Alpine needs `apk add bash curl`. Source: https://code.claude.com/docs/en/setup
- Package repositories (apt, dnf, apk) with `stable` and `latest` channels. Package-manager installs do not auto-update. Source: https://code.claude.com/docs/en/setup
- Pinning and update control: `DISABLE_AUTOUPDATER` stops the background check, `DISABLE_UPDATES` blocks all update paths. For reproducible builds, the docs recommend `npm install -g @anthropic-ai/claude-code@X.Y.Z` in the Dockerfile rather than the devcontainer feature, with `DISABLE_AUTOUPDATER=1`. Source: https://code.claude.com/docs/en/setup and https://code.claude.com/docs/en/devcontainer
- Network storage: a session reads its executable during the run; deleting an old version on shared storage crashes sessions on other machines. Relevant if the pod image mounts a shared home. Source: https://code.claude.com/docs/en/setup
- Official devcontainer: the Dev Container Feature `ghcr.io/anthropics/devcontainer-features/claude-code:1.0`, added to `.devcontainer/devcontainer.json`. The reference container (devcontainer.json, Dockerfile, `init-firewall.sh`) is described as a working example, not a maintained base image. The reference firewall needs `NET_ADMIN` and `NET_RAW` capabilities, and the docs say the firewall is not required for Claude Code itself. Source: https://code.claude.com/docs/en/devcontainer
- Non-root and `--dangerously-skip-permissions`: "The CLI rejects this flag when launched as root, so confirm `remoteUser` is set to a non-root account." Source: https://code.claude.com/docs/en/devcontainer. The permission-mode page gives the error text `--dangerously-skip-permissions cannot be used with root/sudo privileges for security reasons` and says to "use the dev container configuration, which runs Claude Code as a non-root user". Source: https://code.claude.com/docs/en/permission-modes
- Container guidance for the flag: the mode is for "Isolated containers and VMs only", and the docs say "Only use this mode in isolated environments like containers, VMs, or dev containers without internet access, where Claude Code cannot damage your host system." Most tool calls run unreviewed, so the docs recommend auto mode for fewer prompts. Source: https://code.claude.com/docs/en/permission-modes
- Dev-container warning: with the flag, a malicious project can exfiltrate anything inside the container, including the credentials in `<home>/.claude`. Avoid mounting `<home>/.ssh` or cloud credential files. Source: https://code.claude.com/docs/en/devcontainer
- Managed-policy in an image: Claude Code reads `/etc/claude-code/managed-settings.json` on Linux, which a Dockerfile can `COPY` in. Source: https://code.claude.com/docs/en/devcontainer

## 2. Authentication

Precedence (highest first): cloud-provider variables (Bedrock, Vertex, Foundry); `ANTHROPIC_AUTH_TOKEN`; `ANTHROPIC_API_KEY`; `apiKeyHelper` output; `CLAUDE_CODE_OAUTH_TOKEN`; Anthropic profile or federation credentials; subscription OAuth from `/login`. Source: https://code.claude.com/docs/en/authentication

- Subscription plans: Pro, Max, Ultra, Team, Enterprise. The free plan has no Claude Code access. Source: https://code.claude.com/docs/en/setup and https://code.claude.com/docs/en/authentication
- `claude setup-token`: opens the browser flow, prints a one-year OAuth token and does not save it. Set it as `CLAUDE_CODE_OAUTH_TOKEN`. It "requires a Pro, Max, Ultra, Team, or Enterprise plan. It can't establish Remote Control sessions or fetch claude.ai connectors. MCP servers you configure locally still work." Source: https://code.claude.com/docs/en/authentication
- Bare mode does not read `CLAUDE_CODE_OAUTH_TOKEN`; `--bare` needs `ANTHROPIC_API_KEY` or `apiKeyHelper`. Source: https://code.claude.com/docs/en/authentication and https://code.claude.com/docs/en/headless
- The token is intended for "CI pipelines and scripts where browser login isn't available". The GitHub Actions docs use it the same way (`CLAUDE_CODE_OAUTH_TOKEN` secret, `claude_code_oauth_token` input) and warn that a token shared across repositories is tied to the subscriber who ran `setup-token`. Sources: https://code.claude.com/docs/en/authentication and https://code.claude.com/docs/en/github-actions
- Stored login: on Linux, credentials are in `<home>/.claude/.credentials.json` with mode `0600`. On macOS, the Keychain, with the file as fallback. If `CLAUDE_CONFIG_DIR` is set, the file lives under that directory. Source: https://code.claude.com/docs/en/authentication
- Login lifetime: the stored login ends on a date shown by `claude auth status --text`. "Using Claude Code doesn't extend the login." Renew with `/login`. A Remote Control session that outlives the login disconnects, and a background session stops if there is no other saved credential. The exact lifetime of a claude.ai login is not stated in the docs: not settled. Source: https://code.claude.com/docs/en/authentication
- Refresh: an expired claude.ai login "can't refresh" and needs a new `/login`. Source: https://code.claude.com/docs/en/authentication
- Container login: the devcontainer page says the sign-in can fail with a `localhost` error in containers. Use the login URL shown in the terminal, then paste the code. Source: https://code.claude.com/docs/en/devcontainer
- Persisting login across rebuilds: mount a volume at `<home>/.claude`, set `CLAUDE_CONFIG_DIR` to the same path so `<home>/.claude.json` lands in the volume. Source: https://code.claude.com/docs/en/devcontainer. This maps to a PersistentVolumeClaim in a pod.
- Bedrock, Vertex, Foundry: set the provider variables and that provider's credentials. The devcontainer page says to pass them via `containerEnv` or a secret, "rather than mounting credential files". Source: https://code.claude.com/docs/en/devcontainer
- `apiKeyHelper`: a shell script that returns a key, for rotating credentials. Source: https://code.claude.com/docs/en/authentication
- Subscription in third-party products: "Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK. Use the API key authentication methods." Source: https://code.claude.com/docs/en/agent-sdk/overview
- Whether an owner-run pod using its own subscription token falls under that rule is not settled. The docs cover owner-run CI and scripts; they do not cover a hosted service that wraps Claude Code for the owner.

## 3. Headless modes and the Agent SDK

- `claude -p "<prompt>"` runs non-interactively and exits. Exit code 0 on success, non-zero on failure. Source: https://code.claude.com/docs/en/headless
- `--output-format`: `text`, `json`, `stream-json`. The `json` result has `is_error`, `session_id`, `total_cost_usd`. Source: https://code.claude.com/docs/en/headless and https://code.claude.com/docs/en/cli-reference
- `--input-format stream-json` (with `stream-json` output) lets a program feed messages into a running `-p` process on stdin. Closing stdin and stdout can stop background work. Source: https://code.claude.com/docs/en/cli-reference and https://code.claude.com/docs/en/headless
- `--continue`, `--resume <session-id>`, `--resume <transcript.jsonl>`. `claude -p --resume <id> "prompt"` sends a follow-up. Source: https://code.claude.com/docs/en/headless and https://code.claude.com/docs/en/sessions
- Transcripts: JSONL at `<home>/.claude/projects/<project>/<session-id>.jsonl`, 30-day retention by default (`cleanupPeriodDays`). The format is internal and may change between versions. Source: https://code.claude.com/docs/en/sessions
- `-p` sessions are left out of the interactive session picker and of `claude --continue`, but `--resume <id>` still finds them. Source: https://code.claude.com/docs/en/sessions
- Permission handling: `--permission-mode` (`auto`, `dontAsk`, `acceptEdits`, `bypassPermissions`), `--allowedTools`, `--permission-prompts none` for unattended runs (denies anything that would prompt). Source: https://code.claude.com/docs/en/headless
- Plugin and MCP checks in CI: the `system/init` event lists `plugins`, `plugin_errors`, `mcp_servers`, `mcp_server_errors`. Source: https://code.claude.com/docs/en/headless
- Agent SDK: Python and TypeScript packages that run the Claude Code binary as a library, with tools, hooks, subagents, MCP, permissions, sessions, skills and plugins. For other languages, the docs say to run the CLI as a subprocess with `-p --output-format json`. Source: https://code.claude.com/docs/en/agent-sdk/overview
- Agent SDK auth: the overview's note (quoted in section 2) points to API-key methods. The docs do not say whether a subscription token works inside the SDK for a self-run service: not settled. The auth page lists SDK logins as "claude.ai account logins" under `forceLoginOrgUUID`, which suggests the SDK can use a claude.ai login. Source: https://code.claude.com/docs/en/authentication

## 4. Reaching a running session

Remote Control (the official route for driving a local session from claude.ai or the mobile app):
- Outbound only: "Your local Claude Code session makes outbound HTTPS requests only and never opens inbound ports on your machine." Source: https://code.claude.com/docs/en/remote-control
- Requirements: Pro, Max, Ultra, Team or Enterprise; "API keys are not supported"; `/login` through claude.ai; not available with Bedrock, Vertex, Foundry, a custom `ANTHROPIC_BASE_URL`, or an enterprise Claude apps gateway; `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` or `CLAUDE_CODE_DISABLE_FEATURE_FLAGS` turns it off. Source: https://code.claude.com/docs/en/remote-control
- Server mode: `claude remote-control` runs a server in a terminal and serves multiple sessions (`--capacity`, default 32, `--spawn same-dir|worktree|session`). On first run it asks `Enable Remote Control? (y/n)`. In an untrusted directory it asks `Trust <directory>? [y/N]`; when stdin or stdout is not a terminal it cannot ask and exits with `Workspace not trusted`. Source: https://code.claude.com/docs/en/remote-control
- Trust without a terminal: the org docs say the `hasTrustDialogAccepted` flag in `<home>/.claude.json` can be set so `-p` runs apply repository settings. This is the documented pre-trust path, but its use with `remote-control` is not explicitly stated: not settled. Source: https://code.claude.com/docs/en/plugins/org
- Limits: "One remote session per interactive process" outside server mode; the local process must keep running; in server mode, after a long network outage (about 10 minutes) the process exits; on a remote machine, the docs say to run `claude` "inside `tmux`" so it survives. Source: https://code.claude.com/docs/en/remote-control
- Interactive forwarded prompts "stay open until you answer"; some dialogs close after five minutes by default (`dialogExpiry`). Source: https://code.claude.com/docs/en/remote-control
- Teams: an Owner must enable the Remote Control toggle. Zero Data Retention orgs cannot enable it. Trusted Devices (off by default) can require a verified device. Source: https://code.claude.com/docs/en/remote-control

Background sessions (`claude --bg`, agent view):
- `claude --bg "<prompt>"` starts a session that a supervisor runs; "Background sessions don't need any terminal open to keep working." Reattach with `claude attach <id|name>`; `claude respawn <id>`. Source: https://code.claude.com/docs/en/agent-view and https://code.claude.com/docs/en/cli-reference
- Limits: the supervisor and its sessions use the stored credentials; each session uses subscription quota; "Shutting down or restarting your machine stops running background sessions"; an unattached idle session can be stopped after an hour and resumes on the next reply; sessions in `bypassPermissions` need the disclaimer accepted on record. Source: https://code.claude.com/docs/en/agent-view
- Resume with a prompt: `claude --resume <session> "check the tests too"` sends the prompt to a running background session as its next turn and attaches. Source: https://code.claude.com/docs/en/sessions
- Supervisor state lives in `<home>/.claude/daemon/roster.json` and `<home>/.claude/jobs/<id>/state.json`. Source: https://code.claude.com/docs/en/agent-view
- Not checked: whether `--bg` works in a pod without a TTY and with a PID 1 process. Not settled.

Cloud sessions (Anthropic runs them):
- `claude --cloud "<task>"` creates a session on Anthropic infrastructure cloned from GitHub. It "counts toward your plan's usage limits". `claude --teleport` pulls one into a terminal. Requires an Anthropic account, not a third-party provider. Source: https://code.claude.com/docs/en/claude-code-on-the-web
- Cloud sessions use only subscription credentials; an `ANTHROPIC_API_KEY` in the cloud environment does not override them. Source: https://code.claude.com/docs/en/authentication
- Cloud sessions do not read the local `<home>/.claude/settings.json`. Source: https://code.claude.com/docs/en/hooks

Tmux and SSH: no official SSH-specific guidance was found. The Remote Control page recommends `tmux` for a remote machine. Not otherwise settled.

## 5. Plugins and MCP without prompts

- Settings keys (managed or repository): `extraKnownMarketplaces` registers a marketplace; `enabledPlugins` (`plugin@marketplace: true`) force-enables; `strictKnownMarketplaces` allowlists sources; `blockedMarketplaces`; `disableSideloadFlags`. Example managed settings in the source. Source: https://code.claude.com/docs/en/plugins/org and https://code.claude.com/docs/en/settings-reference (index table: `enabledPlugins` "Turn individual plugins on or off per scope", scope "Any file"; `extraKnownMarketplaces` "Register marketplaces for a repository or an organization", scope "Any file")
- Install timing: managed keys apply at session start on every machine. In `-p` and CI, installs run in the background, so set `CLAUDE_CODE_SYNC_PLUGIN_INSTALL=1` to wait before the first query. Source: https://code.claude.com/docs/en/plugins/org
- Repository-level keys: `extraKnownMarketplaces` in `.claude/settings.json` applies only in a trusted folder. The `enabledPlugins` entry does not install the plugin; contributors run `claude plugin install <name>@<marketplace> --scope project`. Source: https://code.claude.com/docs/en/plugins/org
- CLI: `claude plugin marketplace add <owner>/<repo>` (or a path), `claude plugin install <name>@<marketplace>` (prints `Installed plugin ... (scope: user)`), `claude plugin list`, `claude plugin validate`. Source: https://code.claude.com/docs/en/plugins/marketplace-reference (create-a-marketplace page) and https://code.claude.com/docs/en/cli-reference
- Build-time seeding for containers: install into a seed with `CLAUDE_CODE_PLUGIN_CACHE_DIR=/opt/claude-seed claude plugin install ...` at image build, then `CLAUDE_CODE_PLUGIN_SEED_DIR=/opt/claude-seed` at runtime; the plugins still need `enabledPlugins`. Seed marketplaces are read-only and need no git access at runtime. Source: https://code.claude.com/docs/en/plugins/org
- Hooks: defined in settings files, plugin `hooks/hooks.json`, skill and subagent frontmatter. A plugin's hooks merge with user and project hooks when enabled. Source: https://code.claude.com/docs/en/hooks
- Hooks and MCP in `-p`: without `--bare`, `claude -p` runs project hooks and connects `.mcp.json` servers "even in a folder you've never trusted", with no prompt. `--bare` skips hooks, `.mcp.json`, CLAUDE.md and auto memory, and hooks in `--settings` do not run in bare mode. Source: https://code.claude.com/docs/en/headless
- Project MCP: `.mcp.json` at repo root, project scope. Source: https://code.claude.com/docs/en/devcontainer
- Managed-settings file paths: `/etc/claude-code/managed-settings.json` on Linux and WSL, plus an optional `managed-settings.d/` drop-in directory. Source: https://code.claude.com/docs/en/managed-settings

## 6. Injecting an external event into an idle session

- Hooks (`SessionStart`, `UserPromptSubmit`, `Stop`, `Notification`, `PermissionRequest`, `SessionEnd`) fire on Claude Code's own lifecycle, not on outside events. `additionalContext` from a `UserPromptSubmit` or `SessionStart` hook is inserted into context. A hook cannot wake an idle session on its own. Source: https://code.claude.com/docs/en/hooks
- Channels: "A channel is an MCP server that pushes events into your running Claude Code session." Two-way; the reply goes back through the same channel. Events arrive only while the session is open; for an always-on setup, run Claude in a background process or persistent terminal. Source: https://code.claude.com/docs/en/channels
- Channel constraints: research preview; needs claude.ai or Console API key auth (not Bedrock, Vertex or Foundry); Team and Enterprise must enable it; each channel is a plugin that requires Bun; start with `claude --channels plugin:<name>@claude-plugins-official`; only plugins on an allowlist register; a custom channel is tested with `--dangerously-load-development-channels`. Sender allowlists and pairing gate direct messages. Source: https://code.claude.com/docs/en/channels
- Permission relay: a channel that declares it can forward permission prompts to the phone. Anyone who can reply through the channel can approve tool use, so only trusted senders may be listed. Source: https://code.claude.com/docs/en/channels
- Build your own channel: https://code.claude.com/docs/en/channels-reference (fetched only as a link; its content was not read)
- Stream-json input: a process can send messages into a running `-p` session on stdin (section 3). This is a documented route, though Anthropic does not describe it as a channel: the docs warn about closed stdin/stdout. Source: https://code.claude.com/docs/en/cli-reference
- Background sessions: `claude --resume <id> "prompt"` sends a prompt to a background session (section 4). Source: https://code.claude.com/docs/en/sessions
- Cloud sessions: `claude -p "message" --cloud <session-id>` queues a message into a cloud session and exits. Source: https://code.claude.com/docs/en/claude-code-on-the-web

## 7. Telemetry, usage and rate limits

- OpenTelemetry: `CLAUDE_CODE_ENABLE_TELEMETRY=1`, `OTEL_METRICS_EXPORTER=otlp`, `OTEL_LOGS_EXPORTER=otlp`, `OTEL_EXPORTER_OTLP_ENDPOINT`. Metrics include `claude_code.session.count`, `claude_code.cost.usage` (USD, estimated), `claude_code.token.usage`, `claude_code.active_time.total`. Source: https://code.claude.com/docs/en/monitoring-usage
- Subscription quota is not in OTel metrics. The telemetry page does not describe a usage or rate-limit API: not settled from this page. Source: https://code.claude.com/docs/en/monitoring-usage
- Quota signals in headless mode: `system/api_retry` events carry `error` categories including `rate_limit` and `usage_limit` with `resets_at`, when `CLAUDE_CODE_RETRY_WATCHDOG` is set. Source: https://code.claude.com/docs/en/headless
- Login expiry check: `claude auth status --text` prints a `Sign-in ends` line; `claude -p` warns on stderr when the date is under 10 days away. Source: https://code.claude.com/docs/en/authentication
- Telemetry in containers: set variables in `containerEnv`. Credentials should not go in env vars that anyone in the environment can read (the collector token warning). Source: https://code.claude.com/docs/en/monitoring-usage and https://code.claude.com/docs/en/devcontainer
- `DISABLE_TELEMETRY` and `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` are separate. The second also disables Remote Control. Source: https://code.claude.com/docs/en/remote-control

## 8. Official statements on Kubernetes, CI and sandboxes

- Kubernetes: no page on the Claude Code CLI itself was found that describes running it in a Kubernetes pod. The official Kubernetes route is self-hosted environments: a runner in your cluster executes cloud sessions, with "Kubernetes and Compose recipes" in the deploy guide. Public beta, Team and Enterprise only, off by default, and sessions consume organization usage. Runner exit with default `--drain-grace-sec 0` is designed for an orchestrator such as Kubernetes to restart it. Source: https://code.claude.com/docs/en/self-hosted-environments and https://code.claude.com/docs/en/self-hosted-environments-deploy
- GitHub Actions: `anthropics/claude-code-action@v1`, authenticated with `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`. Source: https://code.claude.com/docs/en/github-actions
- CI plugin install: `CLAUDE_CODE_SYNC_PLUGIN_INSTALL`, seed directories (section 5). Source: https://code.claude.com/docs/en/plugins/org
- Bash sandbox on Linux and WSL2: install `bubblewrap` and `socat` (`sudo apt-get install bubblewrap socat`). macOS needs nothing. Source: https://code.claude.com/docs/en/sandbox-setup
- Sandbox is not a boundary: "Bash sandboxing isn't a security boundary... To limit what Claude Code itself can reach, run it in a container or virtual machine." Source: https://code.claude.com/docs/en/sandboxing
- Sandbox fails open by default: when sandboxing is unavailable (for example bubblewrap is missing), commands run outside it. `sandbox.failIfUnavailable: true` makes Claude Code refuse to start. Source: https://code.claude.com/docs/en/sandbox-setup
- Ubuntu AppArmor can stop bubblewrap from starting. Source: https://code.claude.com/docs/en/sandbox-setup
- Sandbox behaviour inside an unprivileged container (nested user namespaces, seccomp): not settled. The docs name only the packages and AppArmor. The `--sandbox` flag for Remote Control was removed in v2.1.300. Source: https://code.claude.com/docs/en/remote-control
- Sandbox and `-p`: a command that needs an unsandboxed retry is denied in a `-p` run with no one to approve it. Source: https://code.claude.com/docs/en/headless

## 9. Gaps and risks

1. No official Kubernetes guidance for the CLI in a pod. Self-hosted environments cover Kubernetes but are Team and Enterprise only, so an individual Pro or Max owner cannot use them. Sources above.
2. Remote Control cannot run from a subscription setup-token. It needs an interactive `/login` whose stored credential expires. Its server mode also needs a one-time `Enable Remote Control? (y/n)` and a trust decision, both interactive. Whether these can be pre-answered for a pod is not settled. Sources: https://code.claude.com/docs/en/remote-control and https://code.claude.com/docs/en/authentication
3. Subscription auth in a hosted or third-party service is restricted (Agent SDK policy). An owner-only pod is not clearly covered. Not settled.
4. Claude Code's subscription login is tied to one person. A pod with one owner's credential is a single point of failure. The docs say a token is tied to its subscriber. Source: https://code.claude.com/docs/en/github-actions
5. Bypass mode is for isolated containers only, and bash sandboxing is not a boundary. The pod's network policy and filesystem limits are the real boundary, and the official firewall is an example, not a requirement. Sources: https://code.claude.com/docs/en/permission-modes, https://code.claude.com/docs/en/sandboxing, https://code.claude.com/docs/en/devcontainer
6. Channels are a research preview. The `--channels` flag syntax and protocol may change, and custom channels need the development flag. Source: https://code.claude.com/docs/en/channels
7. Background sessions stop when the machine (or, by inference, the pod) restarts, and an idle session can be stopped after an hour unattached. Source: https://code.claude.com/docs/en/agent-view
8. Session transcript format is internal and may change between versions; scripts that parse it can break. Source: https://code.claude.com/docs/en/sessions
9. Login-expiry dates are not stated as a fixed lifetime. An unattended pod with a stored claude.ai login will stop when it expires. Source: https://code.claude.com/docs/en/authentication
10. Plannotator Inbox reply delivery: no Anthropic doc describes how an external web app's reply reaches an idle session. Documented options are channels (research preview, Bun, allowlist), stream-json stdin, and `--resume <id> "prompt"` against a background session. Which one, if any, the Inbox uses is not settled from these sources.
11. Not checked: anthropics/claude-code GitHub issues by Anthropic staff, the CHANGELOG, and the devcontainer folder files. Should be checked before a design depends on a specific version.

## Sources index

- https://code.claude.com/docs/en/setup
- https://code.claude.com/docs/en/devcontainer
- https://code.claude.com/docs/en/permission-modes
- https://code.claude.com/docs/en/authentication
- https://code.claude.com/docs/en/headless
- https://code.claude.com/docs/en/cli-reference
- https://code.claude.com/docs/en/sessions
- https://code.claude.com/docs/en/agent-sdk/overview
- https://code.claude.com/docs/en/remote-control
- https://code.claude.com/docs/en/agent-view
- https://code.claude.com/docs/en/claude-code-on-the-web
- https://code.claude.com/docs/en/channels
- https://code.claude.com/docs/en/hooks
- https://code.claude.com/docs/en/plugins/org
- https://code.claude.com/docs/en/plugins/marketplace-reference
- https://code.claude.com/docs/en/managed-settings
- https://code.claude.com/docs/en/settings-reference
- https://code.claude.com/docs/en/monitoring-usage
- https://code.claude.com/docs/en/github-actions
- https://code.claude.com/docs/en/self-hosted-environments
- https://code.claude.com/docs/en/self-hosted-environments-deploy
- https://code.claude.com/docs/en/sandboxing
- https://code.claude.com/docs/en/sandbox-setup
