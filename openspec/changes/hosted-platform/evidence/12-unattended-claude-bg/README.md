# Unattended `claude --bg` in a fresh container: what the image and start script must preset

Research note, 2026-12-21. Primary sources only: code.claude.com docs (fetched as `.md`), the Plannotator launch guide (`docs/agent-guides/inbox-launch.md` in backnotprop/plannotator, read through `gh api`), and `packages/server/inbox-launch-claude.ts` from the same repo. Claude Code was not installed or run. Claims marked `not settled` need a live run.

Source version: no commit or release tag of Plannotator was recorded when the note was written, so each `[PL-src: ...:<line>]` and `[PL-guide: ...]` place is a line of the default branch of backnotprop/plannotator as the GitHub API served it on 2026-12-21, and may have moved since. The platform pins Plannotator 0.29.49 (see `design.md`); re-read a place at that tag before relying on its line number.

Sources are cited as `[doc: <page>#<anchor>]`, `[PL-guide: "<section>"]` for the launch guide, and `[PL-src: inbox-launch-claude.ts:<line>]` for the source. Everything in a Plannotator source comment about a binary (for example "read from the 2.1.316 binary") is Plannotator's own reading, not a Claude doc.

## Summary

1. For trust and bypass consent, `claude --bg` does not hang: it refuses with an error and exits, and both have documented presets. The real hang risks are onboarding (only `IS_DEMO=1` is documented as skipping it), an API-key approval (avoided by not setting the variable), and the dialogs Plannotator lists with no launch setting (terms, Grove, Pro trial).
2. Presets go in user-scope files (`<home>/.claude/settings.json`, `<home>/.claude.json`) and the container environment, not in repository settings: trust gates project-scope `env`, allow rules, marketplaces and `enableAllProjectMcpServers`, and background sessions count bypass consent only from user or managed settings.
3. The supervisor starts itself on the first `--bg`. Its state lives under the config dir; no systemd, launchd or socket setup is documented. Whether it survives the container's main process is `not settled`.
4. `CLAUDE_CODE_OAUTH_TOKEN` from `claude setup-token` is documented as taking precedence over stored login, but whether a supervisor that is already running passes it to a new session is `not settled`. Plannotator passes the token-bearing env through the settings file for that reason.
5. Plugins can be seeded at build time with `CLAUDE_CODE_PLUGIN_SEED_DIR`; the seed build follows `extraKnownMarketplaces` (github source with `ref: stable`), and `enabledPlugins` in user settings turns them on. A session that goes idle for an hour, or a supervisor that stops, ends the process; a reply restarts it from its saved conversation.

## Checklist: what the image and the start script must preset

Image (build time, as the non-root session user):

- [ ] Claude Code at or above 2.1.314 (Plannotator's launch floor; the mod needs 2.1.287). Pin it, and set `DISABLE_AUTOUPDATER=1` so an auto-update does not restart the supervisor mid-run. [PL-guide: "Who hosts the agent"; PL-src:64; doc: env-vars#disable_autoupdater; doc: agent-view#the-supervisor-process]
- [ ] Seeded plugins: `idea-to-code` (marketplace `idea-to-code`, repo `emil-jacero/idea-to-code`, ref `stable`) and Plannotator (marketplace `plannotator`, repo `backnotprop/plannotator`, plugins `plannotator` and `plannotator-run`). Seed dir set by `CLAUDE_CODE_PLUGIN_SEED_DIR`. [doc: plugins/org.md#seed-containers-and-ci; doc: env-vars#claude_code_plugin_seed_dir; PL-src:64; GitHub API for `.claude-plugin/marketplace.json` in each repo]
- [ ] `<home>/.claude/settings.json` (user scope, not repo scope):
  - `extraKnownMarketplaces` for both marketplaces (github `ref` `stable` for idea-to-code) [doc: settings-reference#extraknownmarketplaces]
  - `enabledPlugins`: `idea-to-code@idea-to-code`, `plannotator@plannotator`, `plannotator-run@plannotator` [doc: settings-reference#enabledplugins]
  - `skipDangerousModePermissionPrompt: true` (needed only if bypass is ever used) [doc: settings-reference#skipdangerousmodepermissionprompt; doc: permission-modes#which-mode-a-session-starts-in]
  - `enableAllProjectMcpServers: true` (no MCP approval prompt) [doc: settings-reference#enableallprojectmcpservers]
  - `theme` (for example `"dark"`) and `forceLoginMethod: "claudeai"` (pre-selects the login method on onboarding, does not enforce) [doc: settings-reference#theme; doc: settings-reference#forceloginmethod]
  - `permissions.defaultMode: "default"` as a floor, plus `permissions.allow` for `mcp__plannotator__plannotator_inbox` [PL-guide: "The send", settings file paragraph]
  - `env` for `CLAUDE_*` variables the session needs [doc: settings-reference#env: user and managed env apply at startup]
- [ ] `<home>/.claude.json` (or the file `CLAUDE_CONFIG_DIR` points at): `projects["<clone path>"].hasTrustDialogAccepted = true` for the exact repository root the session runs in. Do not use `$HOME`. [doc: permissions#project-allow-rules-and-workspace-trust; doc: errors#workspace-not-trusted-when-dispatching-a-background-session]
- [ ] `CLAUDE_CONFIG_DIR` set to a writable path if HOME is read-only; it also moves the supervisor's state and the `.claude.json` file. [doc: agent-view#where-state-is-stored; doc: devcontainer#persist-authentication-and-settings-across-rebuilds]

Start script (per run, before `claude --bg`):

- [ ] Environment: `CLAUDE_CODE_OAUTH_TOKEN` from the platform secret store, in the container environment (never in a repo `.claude/settings.json`, where it is ignored). Unset `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` and the `CLAUDE_CODE_USE_*` cloud switches, which all rank above the OAuth token and can trigger an approval prompt. [doc: env-vars#variables; doc: authentication#authentication-precedence; PL-guide: "Startup prompts"]
- [ ] Clone the repo at the path the trust entry names. Write the trust entry with Claude's own lock, or let the session refuse and retry. [PL-src: inbox-launch-claude.ts:909-926; PL-guide: "Trusting a folder"]
- [ ] Start `claude --bg --name "<run name>" --settings <file> --permission-mode auto "<prompt>"` (auto is Plannotator's default; it needs an auto-mode model) in the folder, where `<prompt>` is not empty: a session started without a prompt is listed as `blocked`. Passing `--bg` with `-p` is refused. [doc: agent-view.md, section on starting a background session with `claude --bg`; doc: agent-view#read-session-state-from-a-script]
- [ ] Keep the supervisor alive for the run (see section 6). Check it with `claude daemon status` and `claude agents --json --all`. [doc: agent-view.md, section "Manage sessions from the shell"]

## 1. First-run prompts and their presets

| Prompt or dialog | Shown to `--bg` with no TTY? | Preset | Source |
| --- | --- | --- | --- |
| Workspace trust of the folder | No hang: `--bg` exits with `Workspace not trusted` when no dialog can appear. Pre-accept with `projects["<root>"].hasTrustDialogAccepted = true` in `<home>/.claude.json`. | `<home>/.claude.json` key above. The home folder is never saved, and a parent's trust does not cover allow rules or a nested repo. | [doc: permissions#project-allow-rules-and-workspace-trust]; [doc: errors#workspace-not-trusted-when-dispatching-a-background-session]; [PL-src: inbox-launch-claude-trust.ts (cited by PL-src:909-926)] |
| Onboarding (first-run setup) | Plannotator: a hang (`hasCompletedOnboarding`). Docs confirm only that setup completion is recorded in `<home>/.claude.json`. | `IS_DEMO=1` "skips onboarding" (side effect: hides email and org). `hasCompletedOnboarding` key: `not settled` (undocumented). | [PL-guide: "Startup prompts"]; [doc: devcontainer#persist-authentication-and-settings-across-rebuilds] (record of setup in `<home>/.claude.json`); [doc: env-vars#variables] (`IS_DEMO`) |
| Theme picker | Not documented as a hang. Default is `auto` until first-run setup saves one. | `theme` in `<home>/.claude/settings.json`. | [doc: settings-reference#theme] |
| Login choice (claude.ai or Console) | Only in the terminal's interactive login screen. | `forceLoginMethod` pre-selects, does not enforce. Token path needs no picker. | [doc: settings-reference#forceloginmethod] (line on "can pre-select the method without enforcing it") |
| API key approval (`ANTHROPIC_API_KEY`) | Interactive mode asks once to approve; `-p` always uses the key. Plannotator lists "a new ANTHROPIC_API_KEY to approve" as a hang. | Do not set the variable in the container. | [doc: authentication#authentication-precedence] item 3; [PL-guide: "Startup prompts"] |
| Terms, Grove policy dialog, Pro trial screen | Plannotator lists them as hangs. No launch setting. | `not settled`. Check in a live run. | [PL-guide: "Startup prompts"] |
| Bypass-permissions consent | Refused, not hung, when missing: background ignores the flag and starts in Manual mode, or refuses. Background honors consent only in user or managed settings. | `skipDangerousModePermissionPrompt: true` in `<home>/.claude/settings.json`. | [doc: permission-modes#which-mode-a-session-starts-in] (background paragraph); [doc: settings-reference#skipdangerousmodepermissionprompt]; [PL-guide: "The send"] (consent in `--settings` or `settings.local.json` does not count, Plannotator's reading) |
| Running as root | Bypass refused: `--dangerously-skip-permissions cannot be used with root/sudo privileges`. | Run as a non-root user. | [doc: permission-modes#which-mode-a-session-starts-in] (root message) |
| Plugin trust | Not documented as a prompt for user-scope plugins. A seeded plugin enabled in user settings needs no install. | Seed plus user-scope `enabledPlugins`. | [doc: plugins/org.md#seed-containers-and-ci]; [doc: settings-reference#enabledplugins] |
| MCP server approval (`.mcp.json`) | Plannotator: "New MCP server found" waits and holds the folder's hooks. | `enableAllProjectMcpServers: true` in user or `--settings` (honored in an untrusted folder; the shared project file is ignored there). `disabledMcpjsonServers` still wins. | [doc: settings-reference#enableallprojectmcpservers]; [PL-guide: "Startup prompts"] |
| Critical-path `rm` prompt in bypass mode | Still prompts in bypass mode. With a `PermissionRequest` hook present, Plannotator routes it to its card. | Plannotator's plugin hook; do not set `CLAUDE_CODE_EVEN_MORE_DANGEROUSLY_SKIP_PERMISSIONS`. | [doc: env-vars#variables]; [doc: permission-modes#turn-off-the-critical-path-removal-prompt-in-bypasspermissions-mode] (anchor linked from the page); [PL-guide: "The send"] |

Note on `forceLoginMethod`: the settings-reference line says the terminal login screen reached by `/login` or first-run onboarding "can pre-select the method without enforcing it". Whether a `--bg` session shows that screen at all is `not settled`.

## 2. How `--bg` behaves with no TTY

- Starting: "Claude Code starts it [the supervisor] the first time you background a session or open agent view." [doc: agent-view.md, section "The supervisor process"]. `--bg` may print "Starting background service…" first [doc: agent-view.md, section on starting a background session].
- Needs a user session, systemd, launchd or a socket path? `not settled`. The docs describe the supervisor as a background service and name a "socket directory" that `claude daemon status` prints, but never give its path or a service manager. [doc: agent-view.md, section "Manage sessions from the shell"] (`daemon status`); [doc: agent-view.md, section "Where state is stored"]. The only startup detail: the service "starts from your home directory" [doc: agent-view changelog, v2.1.246]. The Windows note says it is started through PowerShell so it survives the terminal closing [doc: errors#background-service-exited-before-it-became-reachable]; no Linux equivalent is documented.
- Foreground option: `claude daemon run` runs the service in the terminal's foreground, "so the service lasts only as long as that terminal stays open" [doc: errors#background-service-exited-before-it-became-reachable]. Its use as the container's main process is `not settled` on Linux.
- Settings and env that reach a session: settings files (project settings after trust; user and managed `env` at startup) [doc: settings-reference#env]; the dispatching shell's `PATH` and cloud-provider selection [doc: agent-view.md, section "Settings and provider"]; gateway variables from the shell only when the supervisor was started from a shell that exported them [doc: agent-view.md, section "LLM gateway"]. Plannotator: "a session gets the supervisor's env, not its caller's. Only the settings file reaches a session whose supervisor was already running" [PL-src:725-727]. So put everything in the settings file `env`.
- Check from a script: `claude agents --json` (live sessions) and `--all` (also finished), with `state` `working`, `blocked`, `done`, `failed`, `stopped`, and `status` `busy`, `waiting`, `idle` [doc: agent-view.md, section "Read session state from a script"]. `claude daemon status` reports whether the supervisor is reachable [doc: agent-view.md, section "Where state is stored"]. Plannotator's note: the list call "does not start the supervisor" and runs with a placeholder token so it never renews the login [PL-src:84-91].

## 3. `CLAUDE_CODE_OAUTH_TOKEN` and `--bg` sessions

- Generation: `claude setup-token` opens a browser flow and prints a one-year OAuth token; it saves nothing [doc: authentication#generate-a-long-lived-token]. Generate it on a machine with a browser, store it as a secret.
- Precedence: cloud-provider variables, then `ANTHROPIC_AUTH_TOKEN`, then `ANTHROPIC_API_KEY`, then `apiKeyHelper`, then `CLAUDE_CODE_OAUTH_TOKEN`, then profiles, then `/login` [doc: authentication#authentication-precedence]. The env-vars page says it "takes precedence over keychain-stored credentials" and is ignored in project and local settings [doc: env-vars#variables]; the settings-reference lists it as an env variable ignored in project files [doc: settings-reference#variables-claude-code-ignores-in-env].
- `--bg` and supervisor: "The supervisor and its sessions authenticate with the same stored credentials as your interactive sessions" [doc: agent-view.md, section "The supervisor process"]. Troubleshooting for a background `Not logged in`: "If you authenticate with an environment variable such as CLAUDE_CODE_OAUTH_TOKEN, run claude agents from a shell where the variable is set" [doc: agent-view.md, troubleshooting "A background session shows Not logged in"]. So the variable is honored when the supervisor was started with it in its env. Whether an already-running supervisor passes it to a new session: `not settled`.
- Plannotator's Linux sign-in loss: `claude agents --json --all` was run with the saved login. When the login was due, that call started a renewal, which used up the single-use refresh token and exited before saving the new login. "The next session is signed out (every try on Linux, 2.1.301 to 2.1.346)" [PL-src:84-88]. Plannotator's fix sets a placeholder `CLAUDE_CODE_OAUTH_TOKEN` on list calls only, because "a token in the env stands in for the saved login, so nothing is renewed" [PL-src:84-91]. Implication for the platform: a static one-year token has no refresh to lose, so the risk is the saved-login path, not the token path. Whether the token path avoids the refresh race in every version is `not settled`.
- Expired saved login: "A background session in agent view stops making progress if you have no other saved credential" [doc: authentication.md, section on expired sign-in: "Renewing early matters most for sessions that run unattended"].

## 4. Plugin seeding at image build time

Build (network on, once):

```
CLAUDE_CODE_PLUGIN_CACHE_DIR=/opt/claude-seed claude plugin marketplace add <owner>/<repo>
CLAUDE_CODE_PLUGIN_CACHE_DIR=/opt/claude-seed claude plugin install <plugin>@<marketplace>
```
[doc: plugins/org.md#seed-containers-and-ci]

- Build from the declared source: "if user or managed settings declare a seed marketplace's name in extraKnownMarketplaces, build the seed from that source and ref" [doc: plugins/org.md#seed-containers-and-ci]. So declare the idea-to-code marketplace in `<home>/.claude/settings.json` with `"source": {"source": "github", "repo": "emil-jacero/idea-to-code", "ref": "stable"}`. The `ref` is a branch, tag or SHA [doc: settings-reference#extraknownmarketplaces (github source fields); doc: plugins/marketplace-reference#plugin-sources]. The branch name and the marketplace repo are from this repo's `.claude-plugin/marketplace.json` (marketplace `idea-to-code`, plugin `idea-to-code`, source `./`) and `git remote`.
- Plannotator's marketplace: `backnotprop/plannotator`, plugins `plannotator` (source `./apps/hook`) and `plannotator-run` (source `./apps/hook-run`) [GitHub API: `.claude-plugin/marketplace.json` in backnotprop/plannotator]. The `plannotator-run` companion carries the mod's `tool.run` hook for Claude Code 2.1.287 and later [PL-src:64].

Runtime (no network):

- `CLAUDE_CODE_PLUGIN_SEED_DIR=/opt/claude-seed` (colon-separated) [doc: env-vars#claude_code_plugin_seed_dir]. Claude registers the seed's marketplaces at startup and loads plugins from the seed without cloning [doc: plugins/org.md#seed-containers-and-ci].
- Seeds are read-only, autoUpdate forced off [doc: plugins/org.md#seed-containers-and-ci]. "The plugins in a seed aren't enabled on their own": enable them with `enabledPlugins` [same section]. The `enabledPlugins` doc lists user settings as a scope [doc: settings-reference#enabledplugins].
- Verify at build: `claude -p --output-format stream-json --verbose`, `init` event `plugins` paths under the seed [doc: plugins/org.md#seed-containers-and-ci]. Whether this runs without network or auth: `not settled`.
- Fleets without outbound git: seed plus `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` (also turns off plugin auto-update) [doc: plugins/org.md#seed-containers-and-ci].
- Plannotator's launch also needs its config on: `inboxLaunch.enabled` in `<home>/.plannotator/config.json`, absent means on for macOS and Linux [PL-guide: opening section, "On by default, with a switch"]. Config location for the container: `not settled` beyond that line.

## 5. Permission mode for an unattended sandbox

- Modes: `--permission-mode <mode>`; `--dangerously-skip-permissions` equals `--permission-mode bypassPermissions`; `--allow-dangerously-skip-permissions` adds bypass to the Shift+Tab cycle without starting in it [doc: permission-modes#which-mode-a-session-starts-in]; [doc: agent-view.md, section on dispatch defaults] (same flags for `claude agents`).
- Container guidance: "Run fully unattended inside a container: `claude -p ... --dangerously-skip-permissions`. Required: a container, VM, or sandbox runtime; on Linux and macOS, run it as a non-root user" [doc: permission-modes (modes table, "Run fully unattended inside a container")].
- Bypass needs: non-root; consent in user or managed settings (`skipDangerousModePermissionPrompt`); no `permissions.disableBypassPermissionsMode: "disable"` (which makes the flag ignored) [doc: settings-reference#permissions-disablebypasspermissionsmode]; [doc: permission-modes#which-mode-a-session-starts-in].
- Auto mode needs a supported model (Haiku 5.5 is named) and an account that has it; a session that got "unavailable" keeps it off until the session ends [doc: permission-modes#eliminate-permission-prompts-with-auto-mode].
- Plannotator's launch: default `auto` (`--permission-mode auto`); `bypassPermissions` only when the launch record has full permissions and the person's consent is recorded (`--allow-dangerously-skip-permissions` is added only then); otherwise the person's own default mode with no flag. An auto launch's settings file sets `permissions.defaultMode: "default"`. If the CLI refuses `auto`, Plannotator starts again with no flag [PL-guide: "The send"]; [PL-src:194-204, 613-620].
- `--permission-prompts none` is for `-p` runs only; no `--bg` equivalent is documented [doc: headless#turn-off-permission-prompts-in-unattended-runs]. Not settled for `--bg`.

## 6. What stops a background session and how it resumes

- Working, paused on a permission prompt, or attached: the process keeps running. Finished or waiting for a message and unattached for an hour or more: the supervisor "can stop the process to free resources"; the conversation stays on disk. Pin with Ctrl+T to keep it running. [doc: agent-view.md, section "The supervisor process"]. The pin is a UI action; a script-side pin is `not settled`.
- Exited unexpectedly: the supervisor "can restart the process". [doc: agent-view.md, section "The supervisor process"]
- Auto-update: the supervisor restarts itself onto the new version and moves idle sessions [doc: agent-view.md, section "The supervisor process"]. Disable with `DISABLE_AUTOUPDATER=1` [doc: env-vars#disable_autoupdater].
- Supervisor stops: "on macOS and Linux, your sessions stop unless a new supervisor connects within about a minute. To start one, run claude agents in your shell" [doc: agent-view.md, section "The supervisor process"]; [doc: agent-view.md, "Keep sessions running after the supervisor stops"].
- Machine sleep: preserved; processes resume on wake [doc: agent-view.md, opening sections: "Session state persists on disk ... preserved when your machine sleeps"]. Shutdown stops running sessions [same].
- Resume on reply: a stopped session with a saved conversation restarts when replied to or attached. Within 48 hours it shows as failed; after 48 hours as stopped with `ended while the background service was off`; `Enter` then `Enter` resumes [doc: agent-view.md, "Sessions show as failed or stopped after shutdown"]. `claude respawn <id>` restarts a running or stopped session [doc: agent-view.md, section "Manage sessions from the shell"].
- Plannotator's wake: a reply to a stopped launched session respawns it (`claude respawn`) and the stopped line reads "Your reply starts it again" [PL-guide: "Who hosts the agent", the stoppedNote bullet; and "Launching from a reply"]. The respawn path is the mod's bridge poll after reconnecting [PL-guide: "Who hosts the agent"].
- Unattended process ends with the container: `not settled`. Keep the container's main process as `claude daemon run` (foreground) or a supervisor-owning loop, then verify in a live run.

## 7. Gaps and risks (each needs a live run)

1. Supervisor lifecycle in the container: does it need a user session, a socket path or `XDG_RUNTIME_DIR`; does it survive the container's PID 1 exiting; is `claude daemon run` a valid main process on Linux. [doc: agent-view.md, section "The supervisor process"] is silent.
2. Whether `CLAUDE_CODE_OAUTH_TOKEN` reaches a new session when the supervisor was already running without it (only the settings-file `env` is documented as reaching sessions).
3. Onboarding: whether `hasCompletedOnboarding` (or `IS_DEMO=1`) stops the first-run flow in a `--bg` session.
4. Terms, Grove and Pro-trial dialogs: no documented preset; Plannotator lists them as hangs.
5. Whether a plugin-bundled MCP server (the Plannotator inbox tool) triggers an approval prompt in an untrusted folder.
6. Auto mode for Haiku 5.5 in the target account; the refusal path that falls back to default mode, where every prompt then goes to Plannotator's card.
7. Whether the supervisor's 1-hour stop of an idle session is followed by a clean Plannotator wake (respawn) for a reply, with no lost message.
8. Plugin seed without network: whether `plugin marketplace add` with `CLAUDE_CODE_PLUGIN_CACHE_DIR` accepts the branch `stable` as a ref on the command line (the docs show the ref only in settings), and whether the seed loads offline.
9. Claude Code version: the image must carry 2.1.314 or later for `--bg` with Plannotator (PL-guide), and the docs' own version notes vary by feature. Pin it and test the pinned version.
10. Home and state: a non-root user needs a writable config dir (`CLAUDE_CONFIG_DIR`); the jobs directory and `<home>/.claude.json` writes are not verified under a read-only root filesystem.
11. The `setup-token` token has a one-year life [doc: authentication#generate-a-long-lived-token]; rotation is a platform task.
12. Plannotator's Linux sign-in loss (2.1.301 to 2.1.346) is its own reading of a bug; the Claude changelog for the fix is not checked here.
