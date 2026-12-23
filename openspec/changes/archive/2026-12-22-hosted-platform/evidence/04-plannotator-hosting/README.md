# Plannotator: build, version, install, run, and a pinned pod deployment

Date: 2026-12-21. Research only: no upstream code was cloned or run, no Inbox was started or stopped, nothing was committed.
Read sources: the local CLI (`plannotator --version`, `plannotator --help`, `plannotator inbox --help`, `plannotator inbox status --json`, read only), the local plugin cache under `<home>/.claude/plugins/cache/plannotator/`, the local Inbox data folder listing `<home>/.plannotator/inbox/`, and the upstream repo `backnotprop/plannotator` via read-only `gh api` and `gh search`.

Source commits: the upstream places of this note (README line 256, `docs/` lines, and the like) are those of `backnotprop/plannotator` at commit `488a0fc656b3116ed0e81e1f89890371575cf074`, the newest commit of its default branch when this note was committed (16:40 UTC on 2026-12-21). The places of this repo (`i2c.yaml`, `maintainer/test_context_inbox.py`, `skills/context/context-inbox.py`, `skills/setup/CONFIG.md`) are those of `idea-to-code` at commit `f4d834b2433384526e503584fa430f09869bcf59`, the newest commit of its `main` at that time.

## Summary

1. Plannotator is an Apache-2.0, TypeScript/Bun project shipped as a compiled `plannotator` CLI binary from GitHub Releases, plus a Claude Code plugin; the Inbox is its local web server and always binds `127.0.0.1`.
2. Pinning works per release: `install.sh --version <tag>` and the binary release assets; the plugin is pinned by its marketplace and git commit, but the plugin version (0.28.32 locally) and the CLI version (0.29.30 locally, 0.29.49 latest) move independently.
3. Upstream has no Dockerfile, Helm chart or Kubernetes doc, and no server or multi-user mode for the Inbox; the Inbox is one per computer, with state in `<data dir>/inbox/`.
4. The reply wake and the `plannotator_inbox` tool run inside the Claude Code session through the plugin mod, and they reach the Inbox over loopback with a bearer token in `inbox.json`; a Claude session in another pod cannot reach a loopback-only Inbox without a same-network-namespace arrangement that is not settled.
5. Running it pinned in a pod is feasible for the binary and the data folder; the blocking questions are the loopback bind, the cross-pod reach (tailnet or Cloudflare Access are the only documented remote paths), state sharing across pods, and the self-update path. Their status is in the gaps section.

## 1. What it is, licence, runtime, releases, install

- Licence and language: `gh api repos/backnotprop/plannotator` returns `"license":"Apache-2.0"`, `"lang":"TypeScript"`, `"created":"2025-12-28T02:09:40Z"`, `"default":"main"`, `"archived":false`. Both `LICENSE-APACHE` and `LICENSE-MIT` exist in the repo root (`gh api repos/backnotprop/plannotator/contents`).
- Runtime: the local binary is an ELF executable of about 263 MB (`file -L <home>/.local/bin/plannotator`), which fits a Bun-compiled single binary. Upstream says the compiled CLI reads only some `.env` files (`docs/agent-guides/environment.md`, section "Settings from a project .env file"), and the Inbox is "Bun-only" (`docs/agent-guides/inbox-cloudflare-access.md`, first paragraph). `tests/manual/ssh/Dockerfile` installs "Bun, pinned ... bun-v1.4.4". The exact build toolchain of the release binary: not settled.
- Release cadence and tags: GitHub releases are tagged `vX.Y.Z` (`gh api repos/backnotprop/plannotator/releases`). Latest `v0.29.49`, published 2026-12-21T03:19:34Z. Twelve releases in the listed window: v0.29.35 (2026-12-16) to v0.29.49 (2026-12-21), with 0.29.39, 0.29.40 and 0.29.43 absent from the list (reason not settled). Earlier: v0.28.2 to v0.28.9 in early October 2026. Roughly one release every one to two days in December.
- Release assets (`gh api repos/backnotprop/plannotator/releases/latest`): `plannotator-linux-x64`, `plannotator-linux-arm64`, darwin and Windows variants, each with `.gz`, `.tar.xz` and `.sha256`; `plannotator-paste-*` binaries; `plannotator-<ver>-release-sbom.cdx.json`. No container image is listed as an asset.
- Install flags: `apps/marketing/public/install.sh`, usage block: `--version <tag>` ("Install a specific version (e.g. vX.Y.Z or X.Y.Z"), `--minimal` / `--binary-only` ("Install only the plannotator binary"), `--skip-claude-plugin` ("Do not update an installed Claude Code plugin ... skips a --version pin"), `--verify-attestation` / `--skip-attestation`, `--non-interactive`. `MIN_ATTESTED_VERSION="v0.17.2"` is at line 16 of the same script. README (`README.md`, "Install" section, around line 243): "Pinning `--version` skips only GitHub API release resolution, not the release download", and the minimal install at `curl -fsSL https://plannotator.ai/install.sh | bash -s -- --minimal` (around line 248).
- Claude Code plugin pinning: README line 256: `/plugin marketplace add backnotprop/plannotator`, then `/plugin install plannotator@plannotator`. Plugin update path (README, "Updating"): `claude plugin marketplace update plannotator`, then `claude plugin update plannotator@plannotator`; "refreshing the marketplace alone does not update the plugin". `.claude-plugin/marketplace.json` has no version field. The local `<home>/.claude/plugins/installed_plugins.json` records each install with `version` and `gitCommitSha`: `0.28.32` at `gitCommitSha 86538b35...` and `0.28.30` at `bbcaa97c...`, which is the only pin the plugin system records.
- npm: `pi install npm:@plannotator/pi-extension` and `@plannotator/opencode` exist for other hosts (`plannotator inbox --help`, "Connecting yourself"). Not relevant to Claude Code.
- Auto-update: `packages/server/auto-update.ts` (named in `docs/agent-guides/environment.md`, "All variables" / update section) and "Update now" in the window. Whether a pinned pod can turn this off is not settled; `PLANNOTATOR_SKIP_CLAUDE_PLUGIN_UPDATE` only covers the plugin in the installer.

## 2. The pieces and where they run

- CLI binary `plannotator`: local `plannotator --version` prints `plannotator 0.29.30`. On this machine `<home>/.local/bin/plannotator` is the CLI; `plannotator inbox status --json` reports `"version": "0.29.30"`, `"url": "http://localhost:36223/"`, `"tailnet_url": "https://<machine>.<tailnet>.ts.net:36223/"`, `"data_dir": "<home>/.plannotator"`, `"record": "<home>/.plannotator/inbox/inbox.json"` (read only; `plannotator inbox --help` says `status` "only reads").
- Claude Code plugin: local cache `<home>/.claude/plugins/cache/plannotator/plannotator/0.28.32/`, with `.claude-plugin/plugin.json` (`"version": "0.28.32"`) and `hooks/hooks.json`. Hooks: `PermissionRequest` on `ExitPlanMode` runs `plannotator` (timeout 345600 s); `PreToolUse` on `EnterPlanMode` runs `plannotator improve-context`; `SessionStart` with matcher `compact` prints `$PLANNOTATOR_INBOX_REMINDER`. The `modules` entry `./mod/register.ts` is the Claude Code mod that adds the `plannotator_inbox` tool and the reply wake (upstream `docs/agent-guides/claude-code-mod.md`). There is no `.mcp.json` in the plugin folder (`ls` returned none in 0.28.30 or 0.28.32).
- Inbox web server: started by `plannotator inbox` (bare, for the person) or `plannotator inbox --background` (detached, output to `inbox/inbox.log`), per `plannotator inbox --help` ("What it is" and "Chat or Inbox"). Runs on the computer that hosts the agent.
- Inbox MCP stdio server: `plannotator inbox mcp` (help, "How to reach it", item 2). Thin client to the running Inbox's `/mcp` (upstream `docs/agent-guides/inbox-foundation.md`, "Thin client" bullet).
- How a plugin finds the server: through the record `<data dir>/inbox/inbox.json`. Upstream: "Every caller re-reads `inbox.json`" and "the token and serverSession rotate" on restart (`docs/agent-guides/inbox-foundation.md`, restart bullets). Connection routes `/api/inbox/bridge/*` and `/api/inbox/control/*` take "the registry's bearer token, a loopback Host naming this port, and no Origin" (`docs/agent-guides/inbox-phones-and-security.md`, "Connection routes" bullet).

## 3. Networking, auth, TLS

- Bind: "It always binds `127.0.0.1`, whatever `PLANNOTATOR_REMOTE` and `PLANNOTATOR_PORT` say" (`plannotator inbox --help`, "What it is"; `docs/agent-guides/environment.md` line 65: "The Plannotator Inbox ignores it (and `PLANNOTATOR_REMOTE`): it always binds `127.0.0.1`").
- Port: `PLANNOTATOR_INBOX_PORT` (or config `inboxPort`) is a whole number 1024 to 65535; otherwise the port it kept, else random (`environment.md` line 91). Ports 19432 and 8443 to 8450 are reserved by Plannotator itself.
- Remote mode: `PLANNOTATOR_REMOTE=1` binds `0.0.0.0`, but only for plan and review sessions, "Everything else ... stays reachable by anyone who can reach the URL" (`environment.md` line 58). It does not apply to the Inbox.
- Tailnet: `plannotator inbox --tailscale` or `PLANNOTATOR_INBOX_TAILSCALE` runs `tailscale serve --bg --https=<the Inbox's port> http://127.0.0.1:<tailnet-only listener>`, "HTTPS, serve and never funnel", owner only: every request on that listener must carry `Tailscale-User-Login` equal to the machine owner's login (`environment.md` line 89; `docs/agent-guides/inbox-foundation.md`, "Over your tailnet" bullet). Nothing from the tailnet reaches `/mcp`, the bridge, the control routes or the device door: "403 local_only" (same doc).
- Cloudflare Access: opt-in door through the person's own Cloudflare Tunnel and Access, `docs/agent-guides/inbox-cloudflare-access.md`, "Two names, one app".
- Reverse proxy: `PLANNOTATOR_INBOX_PUBLIC_URL` sets the base of links handed to agents for "a reverse proxy, a tunnel, a name another device reaches" (`environment.md` line 90). A proxy that sends `Host: 127.0.0.1` looks local (`environment.md` line 58, nginx example); `PLANNOTATOR_ALLOWED_HOSTS` (line 69) adds allowed hostnames, but that row is written for the plan and review servers and "and the Plannotator Inbox" (line 69 says both).
- Web UI auth: no login page found in the docs read. The window is protected by the Host allowlist (`createRequestHostGuard({ localOnly: true })`), `Sec-Fetch-Site` and Origin checks, and the tailnet owner check. Whether a remote browser can reach the window without the tailnet is not settled.
- Agent calls: `/mcp` refuses any request with an Origin (403 `origin_not_allowed`) and any non-loopback Host (403 `forbidden_host`) (`docs/agent-guides/inbox-phones-and-security.md`).
- TLS: none on the loopback listener. The tailnet path gets HTTPS from `tailscale serve` (Tailscale's certificate). Upstream: "the loopback Inbox is plain `http://`" (same doc).

## 4. State

- Data location: `PLANNOTATOR_DATA_DIR` overrides the base data directory; default `<home>/.plannotator` (`environment.md` line 179).
- Files, from the local folder `<home>/.plannotator/inbox/` (listing only): `inbox.json`, `inbox.log`, `initiatives.jsonl`, `acted.json`, `tags.json`, `pins.json`, `projects/`, `uploads/`, `blobs/`, `comment-drafts/`, `launch/`, `seq.json`, `turned-on`. Upstream: the store is a log of JSON lines (`packages/shared/inbox/store-log/jsonl-log.ts`, file list only; not read in full). Secret-bearing files are mode 0600 (`ls -la`).
- SQLite: the only SQLite hit in upstream code is `packages/shared/inbox/store-log/sqlite-return/`, an export path, not the Inbox store (name-based reading; not settled).
- One Inbox per computer: "One long-lived local server per machine" (upstream `docs/agent-guides/inbox-foundation.md`, first line).
- Two machines: "One Inbox across machines" by pairing (`docs/agent-guides/inbox-machines.md`). Each machine keeps its own Inbox; "A thread lives only on the machine whose agent started it." Links use the tailnet door, `https://<MagicDNS name>:<port>/api/inbox/device/*`, or a loopback address for two Inboxes on one computer (`inbox-machines.md`, "Where the door is" and "No tailnet door").
- Several agent sessions on other hosts sharing one Inbox: not documented as a mode. Linking two Inboxes is the documented route, and it needs the tailnet.

## 5. Session identity and reply delivery

- Session id: Claude Code puts `CLAUDE_CODE_SESSION_ID` and `CLAUDECODE=1` in the environment of every stdio MCP server it starts; Plannotator only reads it (`environment.md` line 97). The mod sets `PLANNOTATOR_SESSION_TAG=claude-code:<session id>` for processes the session starts (`environment.md` line 107). `plannotator inbox call [--session <id>] <action>` takes an explicit session (help).
- Reply delivery: the Claude Code mod runs "a 1 s tick long-polls `POST /api/inbox/bridge/poll` (bearer token)" and submits the reply as a turn with `$.prompt.submit` (`apps/hook/hooks/mod/inbox.ts`, header comment, lines 26 to 33, read through the upstream API; `apps/hook/hooks/mod/inbox-wake-hold.ts`, header, for the refusal handling and retry schedule). So the wake is a loop inside the Claude process, not a push into an idle session from outside.
- Which sessions wake: `docs/agent-guides/claude-code-mod.md`, table at lines 54 to 61: terminal, VS Code panel, Orca chat and the Claude desktop app's Code tab wake; "`headless` (`claude -p`, any other SDK app)" does not ("no" in the wake column). The mod needs Claude Code 2.1.287 or later (`claude-code-mod.md` line 5; `plannotator inbox --help`).
- Without a wake the reply waits: "read the thread later with `read_thread`" (help, "Connecting yourself").
- Inbox-launched sessions: the Inbox can start a stopped coordinator (`packages/shared/inbox/coordinator-wake.ts`, header). Not settled whether that applies to sessions in other pods.

## 6. Container, Kubernetes, server mode

- Dockerfile: none at the repo root. The only Dockerfile is `tests/manual/ssh/Dockerfile` (a test image, `ubuntu:24.04`, installs Bun and openssh-server for SSH remote tests). No Helm, Kubernetes manifest or compose file for the product was found in the tree (`gh api repos/backnotprop/plannotator/git/trees/main?recursive=1`, grep for docker, helm, kube, k8s, compose).
- Docs: `apps/marketing/src/content/docs/guides/remote-and-devcontainers.md` exists; it was not read in this pass (not settled whether it covers containers).
- Server mode: the self-hosted paste service has its own binary (`environment.md`, "Settings from a project .env file": "The self-hosted paste service's binary is the exception"). No multi-user or server mode for the Inbox was found. The Inbox "is one local window per machine" (`inbox-foundation.md`).

## 7. Which Plannotator version idea-to-code depends on

- No version pin. `<repo>` is `<home>/dev/idea-to-code`.
- `i2c.yaml` line 4: `global.plannotator: on` (the switch, not a version). `skills/setup/CONFIG.md` line 24: `global.plannotator` "`on` sends the questions, gates and reports of a run to the Plannotator Inbox, `off` to the chat".
- `.claude-plugin/plugin.json` has no `dependencies` key (`grep -n depend`), so the flow does not declare the Plannotator plugin.
- Version mentions, all as field-name compatibility notes, not pins:
  - `maintainer/test_context_inbox.py` line 4: "fixture Inbox is ... Plannotator 0.29.29 field names only"; lines 1059, 1297, 2506 say the same.
  - `docs/research/chief-of-staff/plannotator-surface.md` line 3: "of plannotator 0.29.17 on this machine"; `docs/research/chief-of-staff-router.md` lines 136 and 224.
  - `skills/context/context-inbox.py` line 51: reads "the Plannotator version" from Plannotator's own files.
- Runtime dependency is the `plannotator_inbox` tool from the Claude plugin and the `plannotator` CLI on PATH; the repo code reads Plannotator's files under the data dir (`skills/context/context-inbox.py`, docstring: "It only reads Plannotator's files").
- Local state: CLI 0.29.30 on PATH; plugin cache 0.28.32 (active per `installed_plugins.json`), 0.28.30 also present; upstream latest 0.29.49. The CLI and plugin already differ by minor versions on this machine.

## 8. Gaps and risks for a pinned pod deployment

1. Loopback bind: the Inbox and its `/mcp` and bridge routes answer only on `127.0.0.1` with a loopback Host. A Claude session in another pod cannot reach it unless it runs in the same pod and network namespace, or a proxy forwards a loopback Host. Upstream provides no supported "bind to pod IP" switch for the Inbox (`environment.md` line 65). Not settled whether a sidecar proxy in the same pod works without breaking the Host rules.
2. The owner's browser reach: the documented routes are the tailnet (`tailscale serve`, owner login) and Cloudflare Access. A pod needs a Tailscale sidecar or a Cloudflare Tunnel; neither is in the repo. Not settled whether the owner-only login check works in a pod (it reads `tailscale status --json`).
3. Pinning: `install.sh --version vX.Y.Z` pins the binary download, and the plugin pins by git commit or marketplace version. The plugin's own version and the CLI's diverge (0.28.32 vs 0.29.30 here). A pod image must pin both and check that the mod (2.1.287 or later) matches the CLI.
4. Self-update: `packages/server/auto-update.ts` and "Update now" exist upstream; whether a pod can disable them is not settled (the managed-settings file covers only `share`, `shareUrl`, `pasteUrl`, `guideShareUrl`, `telemetry` and `jina`, `environment.md` "Managed settings").
5. State: `<data dir>/inbox/` holds tokens and everything agents sent. A pod needs a persistent volume, and two pods must not share one data dir (`inbox.json` holds the one live record and token; not settled what happens with two writers).
6. Tokens rotate on each restart ("the token and serverSession rotate", `inbox-foundation.md`), so a pod restart changes the endpoint agents read from `inbox.json`; the Claude session in another pod has no way to re-read a file on another pod's volume.
7. Telemetry and pings: a daily ping and anonymous usage totals exist; `DO_NOT_TRACK` or `NO_ANON_PING` turn them off (`environment.md`, "Settings from a project .env file"; "managed settings" `telemetry: false`). Whether the pod should set them is a decision, not settled.
8. Headless sessions: `claude -p` pods get the tool but no reply wake (`claude-code-mod.md` table). Any Claude session in a pod that must receive a reply needs a long-lived interactive session.
9. Platform: a Linux container needs a glibc-compatible build; the release list has `plannotator-linux-x64` and `plannotator-linux-arm64`. Not settled whether the binary needs more than glibc at runtime (`file` shows a dynamically linked ELF against `/lib64/ld-linux-x86-64.so.2`).
10. Support: the upstream docs describe a laptop Inbox; a pod deployment is not a documented configuration, so every step above is an inference until tested.

## Sources

- Local: `plannotator --version`, `plannotator --help`, `plannotator inbox --help` (full guide, read via the tool-result file), `plannotator inbox status --json`, `<home>/.claude/plugins/cache/plannotator/plannotator/0.28.32/.claude-plugin/plugin.json`, `.../hooks/hooks.json`, `<home>/.claude/plugins/installed_plugins.json`, `<home>/.plannotator/inbox/` listing.
- Upstream (read only): `gh api repos/backnotprop/plannotator`, `.../releases`, `.../releases/latest`, `.../git/trees/main?recursive=1`, `.../contents/README.md`, `.../contents/apps/marketing/public/install.sh`, `.../contents/docs/agent-guides/environment.md`, `.../inbox-foundation.md`, `.../inbox-machines.md`, `.../inbox-phones-and-security.md`, `.../inbox-cloudflare-access.md`, `.../claude-code-mod.md`, `.../apps/hook/hooks/mod/inbox.ts`, `.../apps/hook/hooks/mod/inbox-wake-hold.ts`, `.../packages/shared/inbox/coordinator-wake.ts`, `.../tests/manual/ssh/Dockerfile`.
- Repo: `<home>/dev/idea-to-code/i2c.yaml`, `skills/setup/CONFIG.md`, `.claude-plugin/plugin.json`, `maintainer/test_context_inbox.py`, `docs/research/chief-of-staff/plannotator-surface.md`, `skills/context/context-inbox.py`.
