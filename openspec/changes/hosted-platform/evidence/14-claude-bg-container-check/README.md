# Check 14: `claude --bg` unattended in a container

## Hypothesis

In a fresh non-root container with no TTY and no browser, an image with presets plus only `CLAUDE_CODE_OAUTH_TOKEN` starts `claude --bg`, loads the seeded idea-to-code and Plannotator plugins, hangs on no startup prompt, and keeps running under the supervisor.

## Setup

- Base `node:22-bookworm-slim`, plus git, python3, procps. User `agent` (uid 1001, non-root). Work repo: `/srv/agent/work` (one commit).
- Claude Code pinned to 2.1.353 (npm latest on 2026-12-21; build arg `CLAUDE_VERSION`). `DISABLE_AUTOUPDATER=1` (research, checklist and section 6).
- Seed at `/opt/claude-seed`, built as `agent` with `CLAUDE_CODE_PLUGIN_CACHE_DIR`: `claude plugin marketplace add emil-jacero/idea-to-code#stable` (branch `stable`, installed 0.16.0) and `backnotprop/plannotator` (0.29.49); installed `idea-to-code@idea-to-code`, `plannotator@plannotator`, `plannotator-run@plannotator` (research section 4).
  - Finding: with `extraKnownMarketplaces` declaring `ref: stable`, `marketplace add emil-jacero/idea-to-code` is refused (source mismatch); the `#stable` suffix on the command line is accepted. This settles research gap 8 for the command line.
  - Finding: `claude plugin list` shows the seeded plugins only when `CLAUDE_CODE_PLUGIN_CACHE_DIR` also points at the seed; `CLAUDE_CODE_PLUGIN_SEED_DIR` alone listed only built-ins. The image therefore sets both variables to `/opt/claude-seed`.
- `<home>/.claude/settings.json` (`settings.json` here): `theme`, `forceLoginMethod: claudeai`, `skipDangerousModePermissionPrompt`, `enableAllProjectMcpServers`, `permissions.defaultMode: default` plus allow for `mcp__plannotator__plannotator_inbox`, `extraKnownMarketplaces`, `enabledPlugins` (research checklist, section 1).
- `<home>/.claude.json` (`claude.json` here): `hasCompletedOnboarding: true` (undocumented key, research gap 3), `theme`, and `projects["/srv/agent/work"].hasTrustDialogAccepted: true` (research section 1, trust row). `IS_DEMO` is not set: the research marks it as a side-effect option, and the onboarding key is tried first.
- Not installed: Plannotator's CLI. Expect the mod to report no Inbox to connect to.

## Run

```
export CLAUDE_CODE_OAUTH_TOKEN=<token from claude setup-token>
sh evidence/14-claude-bg-container-check/run.sh   # from the change folder
```

The token goes to the container by name only (`-e CLAUDE_CODE_OAUTH_TOKEN`), is scrubbed from all output, and is never written to a file. It takes about 1 to 3 minutes once the image is built. It writes `outcome.txt` next to the script and exits non-zero on any FAIL.

## Outcome

The run below was made with the container home in the default home folder of the user `agent`. For the public repo's leak check, the home is now `/srv/agent` in the Dockerfile, `claude.json`, `run.sh` and the recorded `outcome.txt`; nothing else changed.

Without a token (tested):

- The image builds; the pinned version reports 2.1.353; the container user is uid 1001.
- `claude plugin list` in the container lists all three seeded plugins, enabled, at user scope, with no network.
- `run.sh` with no token exits 2 at once with a clear message.
- With a fake token, `claude --bg` starts the supervisor ("Starting background service") and the session in about 1 second, with no onboarding, theme, trust or MCP prompt. The session goes to state `blocked`, status `idle`, with `API Error: 401 OAuth access token is invalid. Please run /login`; the request to the API already carried the idea-to-code skills. The supervisor stayed reachable 30 seconds later while the container's PID 1 was `sleep`. A bad token is therefore fast and visible (no hang). `run.sh` marks it FAIL on started and on no-prompt-hang, with the error text, and the run takes about 40 seconds.
- Not yet seen: a real reply, the MCP server names (the mod without an Inbox), terms or Pro-trial dialogs with a real account, whether the token reaches a session through the supervisor.

Owner run (2026-12-21T13:28:51Z, real token from `claude setup-token`, run through a Plannotator Run card): exit 0 after 41 s.
`claude --bg` printed `backgrounded · 61a0d566 · proto-check`; the state was `done/idle` after 5 s; the transcript shows `"api-request-route": {"provider":"anthropic","credential":"login"}` and a completed turn of 4.2 s, with no API error and no prompt. PASS on started, no-prompt-hang, plugins-loaded and still-alive.
Surprise: the idea-to-code Stop hook failed with `ModuleNotFoundError: No module named 'yaml'`, so the image needs PyYAML (python3-yaml).
Not covered: the reply text itself (the transcript tail cut it off), the one-hour idle stop, and the Plannotator mod's connection (no Inbox in this check).
Hypothesis held. A fresh non-root container with the presets started an unattended `claude --bg` session on the subscription token with no prompt and kept its background service up.
