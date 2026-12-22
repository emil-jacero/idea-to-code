# 08. Can agents on other machines use one Plannotator Inbox that runs elsewhere?

## Summary

1. Answer: not as a supported hosted setup. Upstream has no "one Inbox, many remote agents, behind an auth proxy" mode. Remote agents can reach an Inbox in two documented ways only: a cloud-agent pairing that calls through Plannotator's own relay, or Inbox-to-Inbox "machine" linking over a Tailscale tailnet.
2. Every local agent path is loopback-bound: `/mcp`, the Claude Code mod's wake (`/api/inbox/bridge/*`), `plannotator inbox call`, and the `context-inbox` reader all assume the agent shares the Inbox's computer and disk. The Inbox "always binds 127.0.0.1" and ignores `PLANNOTATOR_PORT` and `PLANNOTATOR_REMOTE`.
3. The Inbox has no user model. It is single-owner ("Plannotator is single player: there is no other tier"). Its trust is network position: loopback with no forwarding header counts as the owner. An authenticating reverse proxy in front of it is refused by design (`X-Forwarded-For`, Tailscale and Cloudflare headers get `403 local_only`).
4. The only remote-agent path that does not need a shared disk or inbound reach is the cloud-agent pairing string (`plannotator-pairing-2.`) with the relay. The relay is run by Plannotator and its code is private, so self-hosting it is not settled.
5. Smallest upstream change for an authenticated hosted Inbox: a trusted-identity listener modelled on the Cloudflare Access door (`cf-access-verify.ts`: JWKS, audience, allowlist, Host pinning). It would accept a verified JWT from the proxy and dispatch it as the owner, and it would let agent routes through. Nothing like this exists upstream.

## Scope and coverage

- Upstream repo `backnotprop/plannotator` read through the GitHub API (`gh api`), read-only. Nothing cloned, nothing run from upstream. Local read-only help: `plannotator inbox --help` (output saved to a tool-results file; quoted below) and `plannotator --help`. The Inbox was not started, stopped or changed.
- Read in full: `docs/agent-guides/inbox-cloudflare-access.md`, `inbox-phones-and-security.md`, `tests/manual/ssh/` (all four files), `apps/marketing/src/content/docs/guides/remote-and-devcontainers.md`, `packages/shared/inbox/agent-pairing.ts`, `packages/shared/remote-session.ts`, `adr/implementation/inbox-mobile.md` section 13.
- Read in part (targeted by keyword and section, not end to end): `inbox-machines.md` (242 lines, very long paragraphs), `inbox-foundation.md`, `environment.md`, `claude-code-mod.md`, `server-and-storage.md`, `inbox-notifications-and-agents.md` (cloud agents), `inbox-accounts.md` (head only), `inbox-mobile.md` sections 4 and 13 and the relay summary, `inbox-relay.ts` (fetched, not read), `inbox-agent-door.ts` (checks grepped), `inbox-tailscale.ts` (fetched, not read), `inbox-call-command.ts` (read in the parts that find the Inbox), `registry.ts` (header and read functions), `bridge.ts` (mod, header and URL helpers), `detect-origin.ts` (not relevant, skimmed), `inbox-mcp-shim.ts` (grep only).
- Not read: `inbox-run-and-secrets.md`, `inbox-launch.md`, `opencode`-side docs, `tests/devcontainer*`, the Inbox server's own bind code (only the docs' claim is cited), `packages/server/inbox-tailscale.ts` owner check (only the doc's description is cited), `packages/shared/config.ts` resolvers.
- Local idea-to-code code read: `<home>/dev/idea-to-code/skills/context/context-inbox.py`.
- Where docs and code are not both read, the claim is marked `not settled`.

Citation form: `repo:path:line` means upstream `backnotprop/plannotator`, the default branch, line numbers in the fetched copy. `local:` means a file on this machine.

Source version: no commit or release tag of upstream was recorded when the note was written (2026-12-21), so each `file:line` place of this note is a line of the default branch as the GitHub API served it that day, and may have moved since. The note itself says which release the local `plannotator` binary is was `not settled`. The platform later pins Plannotator 0.29.49 (see `design.md`); re-read a place at that tag before relying on its line number. The `local:` places are lines of `skills/context/context-inbox.py` of this repo as it stood on that day; no commit of it was recorded either.

---

## 1. Every supported way an agent on another machine reaches an Inbox

| Way | Status upstream | Steps | What is shared |
|---|---|---|---|
| Cloud-agent pairing via relay (agent door) | Built; the relay is owner-deployed ("until it is, pairing gives a version 1 string") | Person adds a cloud agent in Settings → Cloud agents. The Inbox mints an agent device (`platform: "agent"`), returns the pairing string once: `plannotator-pairing-2.<base64url {d,t,s,r,m}>` (device id, `tok_` token, pairing secret, relay origin, mailbox id). The routine sets it as `PLANNOTATOR_PAIRING`; `plannotator inbox call <tool>` posts a sealed command to the relay; the Inbox dials out to the relay and applies it in-process through the agent door. | Agent sees the whole Inbox with the same reach as a local agent, but only tools `/mcp` serves, and it cannot answer, approve, pick questions, read drafts or list devices (`adr/implementation/inbox-mobile.md:1603-1663`, section 13). Files come as bytes, not paths. |
| Cloud-agent pairing, version 1 (no relay) | Built, loopback only | `PLANNOTATOR_PAIRING` plus `PLANNOTATOR_PAIRING_DOOR=http://127.0.0.1:<port>`. The door must be loopback (`apps/hook/server/inbox-call-command.ts:513-519`, `loopbackDoor`). | Same as above, but only for a process on the Inbox's own computer. Not a remote path. |
| Cloud-agent webhook wake | Built | The Inbox POSTs a person's message to the agent's webhook URL with `Authorization: Bearer <key>` (Devin/Manus/Capy variants). "A wake … goes from this computer straight to the agent's own service", not through the relay. Optional: an agent without one polls its signal address (`GET /v1/mailboxes/:mbx/signals/:token`). | `repo:docs/agent-guides/inbox-notifications-and-agents.md:389-405`; `adr/implementation/inbox-mobile.md` section 13 "Waking" and "The signal". |
| Inbox-to-Inbox "machine" link | Built; Tailscale only | On the machine being linked: `plannotator inbox link --offer [--tailscale]` prints `plannotator://link?v=1&id=…&name=…&tailnet=…&secret=…&code=…`. On the other: `plannotator inbox link <code> [--address <host:port>] [--back <host:port>] [--one-way]`. Both Inboxes publish a "door" on `tailscale serve` (ports 8443 to 8450). | Each Inbox keeps its own threads and projects. The merged view (`?machines=1`) shows the other Inbox's rows read-only through the forward. Agents on machine B can read and reply to machine A's threads via `agent-read`, `agent-reply`, `far-wake` (`repo:docs/agent-guides/inbox-machines.md:17, 21-25, 35`). |
| `plannotator inbox mcp` over HTTP (`/mcp`) | Loopback only | The MCP server is `http://127.0.0.1:<port>/mcp`. It refuses any request with an Origin (`403 origin_not_allowed`) and any Host that is not a loopback name with the Inbox's port (`403 forbidden_host`) (`repo:docs/agent-guides/inbox-phones-and-security.md:35`). The port "can change when the Inbox restarts". | Nothing remote. Through `ssh -L`, the forward must keep the same port number (same file, line 35). |
| SSH port forwarding | Not supported for the Inbox | `ssh -L <port>:127.0.0.1:<port>` reaches the window, but `/mcp` refuses Host `localhost:<other port>`. Docs call a forwarded port "reads as this computer" (`inbox-phones-and-security.md:36`). The SSH guides (`inbox-machines.md:17`) say "SSH between peers is out by design (laptops have no sshd and sit behind NAT)". | Not applicable. The SSH guides in `apps/marketing/src/content/docs/guides/remote-and-devcontainers.md:115-130` cover review and plan sessions only. |
| Devcontainer / Docker forwarding | Not documented for the Inbox | The devcontainer and Docker sections (`remote-and-devcontainers.md:94-146`) are about review sessions with `PLANNOTATOR_REMOTE=1`, which the Inbox ignores (`environment.md:65`). `PLANNOTATOR_INBOX_MCP_COMMAND` (`environment.md:83`) lets a sandbox or devcontainer wrap `plannotator inbox mcp` in a stdio command, but the wrapper still runs on the Inbox's computer. | Not applicable. |
| Tailnet window (owner's browser) | Built; owner only | `plannotator inbox --tailscale` / `PLANNOTATOR_INBOX_TAILSCALE`. A second loopback listener behind `tailscale serve`. Owner login only. | The owner's browser. `/mcp`, `/api/inbox/bridge/*`, `/api/inbox/control/*` and the device door answer `403 local_only` (`inbox-foundation.md:79`). |
| Cloudflare Access door (owner's browser) | Built; owner email allowlist | `plannotator inbox cloudflare-access setup` creates a tunnel, two hostnames (`host`, `sessionHost`) and a one-time-PIN Access app. The door verifies `Cf-Access-Jwt-Assertion` (RS256, team JWKS, `aud`, `exp`/`nbf`/`iat`), then checks an allowlisted e-mail (`repo:docs/agent-guides/inbox-cloudflare-access.md:21-27`). | Dispatched as the tailnet owner. "No `/mcp`, no connection routes, no device door" (same file, line 35). |
| Phones (device door) | Built; off by default | `PLANNOTATOR_INBOX_PHONES=1`. Pairing via QR and six digits. Device tokens `tok_…`, hashed at rest. | A phone's allowlist; agent tokens are refused there (`403 agent_not_accepted_here`) (`inbox-phones-and-security.md:18, 51`). |

What the upstream docs say is shared:

- Threads, projects and messages: stay on the Inbox that holds them (`inbox-machines.md:3`: "A thread lives on one machine, so the action goes to that machine").
- Agent sessions: each Inbox keeps its own. The cloud agent's identity is `cloud.<12 hex>`; "one identity per pairing" (`repo:docs/agent-guides/inbox-notifications-and-agents.md:393`; `adr/implementation/inbox-mobile.md` section 13, step 4).
- Files: a cloud agent sends bytes (16 MiB per call, 100 MB in pieces). It cannot name a path on the Inbox's computer (`repo:docs/agent-guides/inbox-notifications-and-agents.md:391-393`).

## 2. How the agent-side CLI and the Claude Code mod find the Inbox

Environment and files:

- `PLANNOTATOR_DATA_DIR`: the data folder; default `<home>/.plannotator` (`environment.md:179`). The Inbox's registry is `<data>/inbox/inbox.json` (`packages/shared/inbox/registry.ts:2-4, 37`).
- Registry fields: `{ v, pid, port, url, version, token, serverSession, startedAt, … }` (`registry.ts:4`). The token rotates on every start and guards only the connection routes; callers re-read it on every call and never cache the port or token (`registry.ts:10-12`).
- `plannotator inbox call` (local): reads the registry through `deps.ensureRunning()`, then `fetch("http://127.0.0.1:${entry.port}/mcp")` with no token header (`apps/hook/server/inbox-call-command.ts:311`). `/mcp` takes no bearer token.
- `plannotator inbox call` (paired): `PLANNOTATOR_PAIRING` (the pairing string). With `PLANNOTATOR_PAIRING_DOOR`, it calls `${door}/api/inbox/agent/call` with `Authorization: Bearer <tok_>`, and `door` must be `127.0.0.1`, `localhost` or `[::1]` with a port and no path (`inbox-call-command.ts:352-370, 513-519`). Without the door it goes through the relay (`inbox-call-command.ts` paired branch; `packages/shared/inbox/agent-pairing.ts:26-36`, which allows `https:` or loopback `http:` relay URLs).
- The mod's wake: `bridge.ts` builds `http://127.0.0.1:${port}` as a literal ("e.g. `http://127.0.0.1:4321`; always the loopback literal") and sends `authorization: Bearer <token>` with no Origin (`apps/hook/hooks/mod/bridge.ts:11, 97-109, 158`). That file's own paths are `/api/ai/bridge/poll|event` (the review AI bridge). The Inbox's wake routes are `/api/inbox/bridge/poll` and `/api/inbox/bridge/event` (`repo:docs/agent-guides/server-and-storage.md:592-593`; `inbox-notifications-and-agents.md:236-237`). Both are connection routes and take the registry token, a loopback Host, and no Origin (`inbox-phones-and-security.md:38`).
- Can they target a non-loopback URL: no `PLANNOTATOR_INBOX_URL`, no host variable, and no registry-URL override for the CLI or the mod were found in the docs read. Non-loopback targets exist only on the relay path and the tailnet link path, which is tied to the pairing string (relay origin) or to a `link` address. `not settled` for a URL env var the docs do not mention.
- Port: `PLANNOTATOR_PORT` is ignored; the port is `PLANNOTATOR_INBOX_PORT` / `inboxPort`, else the last run's `home_port`, else random (`environment.md:65, 91`; `inbox-foundation.md:74`).
- Public URL: `PLANNOTATOR_INBOX_PUBLIC_URL` (or `inboxPublicUrl`) is the base of every link handed to agents (`#thread=<id>` in `url` fields and wake text). It does not change binding, Host checks or the registry (`environment.md:90`; `inbox-foundation.md:92`). A proxy or tunnel whose address is set this way still needs an authenticating front that the Inbox does not provide.

Tool output, `plannotator inbox --help` (saved output, lines 7 and 41-43): "It binds 127.0.0.1 whatever `PLANNOTATOR_REMOTE` and `PLANNOTATOR_PORT` say"; "Streamable HTTP at `http://127.0.0.1:<port>/mcp`. The port can change when the Inbox restarts … A request that carries an `Origin` header is refused."

## 3. Auth model

Credentials that exist:

| Credential | Holder | Checked on | Lifetime |
|---|---|---|---|
| Registry `token` (32 random bytes hex) | Local readers of `inbox.json` | Connection routes only: `/api/inbox/bridge/*`, `/api/inbox/control/*` (`registry.ts:10-12`; `phones-security.md:38`) | Rotates on every Inbox start |
| None (`/mcp`) | Any process that can reach `127.0.0.1:<port>` with a loopback Host and no Origin | `/mcp` guard (`phones-security.md:35`) | Port changes on restart |
| Phone `tok_` device token | Phone | Device door, hashed at rest (`phones-security.md:9-10, 18`) | Until Remove |
| Cloud-agent `tok_` token | Cloud agent, from the pairing string | Agent door, `Bearer` (`adr/.../inbox-mobile.md` section 13, step 2) | Until Remove or re-pairing (`POST /api/inbox/cloud-agents/:session/pairing` revokes and mints a new one) |
| Linked-machine token | Other Inbox | Door routes only a machine can reach (`inbox-machines.md:19`) | Until unlink |
| Relay mailbox secret `M` and device secret `R` | Inbox and each device | Relay bearer (SHA-256 at the relay) (`adr/.../inbox-mobile.md` section 4, lines 238-255) | Mailbox lifetime |
| Tailnet owner login | Tailscale (`Tailscale-User-Login`, served by `tailscale serve`) | Tailnet listener only; must equal the machine's owner login (`inbox-foundation.md:77`) | Per request |
| Cloudflare JWT | Cloudflare Access | Door checks 1 to 7 (`cloudflare-access.md:21-31`); `CF_Authorization` cookie never read | Per request |

Host and Origin rules:

- Host: `createRequestHostGuard({ localOnly: true })` on every request, before any route (`server-and-storage.md:218-220`). Accepted names: `localhost`, `*.localhost`, `127.0.0.0/8`, `[::1]` (`server-and-storage.md:222`). `PLANNOTATOR_ALLOWED_HOSTS` extends this for the Inbox too (`environment.md:69`).
- `/mcp`: refuses any Origin (`403 origin_not_allowed`) and any non-loopback Host with this port (`403 forbidden_host`) (`phones-security.md:35`). This may be stricter than `PLANNOTATOR_ALLOWED_HOSTS`: `environment.md:69` says the allowlist covers the Inbox, while `phones-security.md:35` says `/mcp` refuses non-loopback Hosts. `not settled` which applies; the code was not read.
- Writes: `isSameOriginOrNoOrigin` (`403 cross_origin`), then a stale-tab guard (`409 session_mismatch`) (`phones-security.md:43`).
- The window's port refuses any request carrying `Tailscale-Headers-Info`, `Tailscale-User-Login` or `X-Forwarded-For` (`403 local_only`) (`phones-security.md:37`), and Cloudflare's `cf-*` edge headers (`cloudflare-access.md:30`).

Owner checks:

- Tailscale: the owner is the login that owns this machine, read from `tailscale status --json` (`Self.UserID` → `User[id].LoginName`), compared case-insensitively. Another login gets `403 tailnet_identity_refused`; a tagged peer `403 tailnet_identity_required`. A machine with no owner must name one in `inboxTailscaleAllow` (`inbox-foundation.md:77`).
- Cloudflare: one allowlisted e-mail, "one owner gets everything, and nobody else gets in" (`cloudflare-access.md:3`). The Access app allows one typed e-mail (`cloudflare-access.md:48`).

Reverse proxy behaviour:

- A proxy that sets `X-Forwarded-For`, `Tailscale-*`, or `cf-*` headers is refused on the window's port (`403 local_only`) (`phones-security.md:37`; `cloudflare-access.md:30`).
- A proxy that sets none of those headers "reads as this computer": `inbox-phones-and-security.md:36` says so for `ssh -L`, a bare TCP forward and a proxy "set to add none". `inbox-machines.md:28-35` describes the same rule for loopback link-back (`cameFromThisComputer`).
- So the Inbox treats "loopback arrival, no forwarding header" as the owner. There is no login at the window's port. Behind an oauth2-proxy or Pomerium that reaches the Inbox over the pod network, the Inbox sees a non-loopback peer, and the only thing that keeps it out is the Host check (`localhost` only) and the header refusals. A proxy that forwards the public Host hits `403 forbidden_host` unless `PLANNOTATOR_ALLOWED_HOSTS` names it (`environment.md:69`). `not settled`: whether a non-loopback connection with a loopback Host and no forwarding header is refused anywhere (the code was not read).
- A proxy can be given a public origin with `PLANNOTATOR_INBOX_PUBLIC_URL`, but that changes only links, not the Host checks or the bind (`environment.md:90`).

## 4. Does the agent side need the Inbox's data files?

- The CLI and `/mcp` do not read files: they call the Inbox over HTTP on loopback (`inbox-call-command.ts:311`). The registry file is read on the same disk to find the port and token.
- The paired/relay path does not read the Inbox's files either. The agent's attachments and pictures are sent as bytes (`adr/.../inbox-mobile.md` section 13 step 6; `inbox-notifications-and-agents.md:391-405`).
- `idea-to-code`'s `context-inbox` reads the Inbox's files directly. It reads `PLANNOTATOR_DATA_DIR` (default `<home>/.plannotator`) and loads project folders under `<data>/inbox/projects/…` (`local:<home>/dev/idea-to-code/skills/context/context-inbox.py:485-486, 157-166, 506`). It needs the Inbox's data folder on its own disk.
- Consequence: if the Inbox runs in another pod, `context-inbox` would find no data folder. It then writes one `off`-style note and the cursor (`context-inbox.py`, "No Plannotator data folder … one `off` note per run"). Pulling the data across is not a supported upstream feature; a shared volume would give the Inbox's own files to every sandbox, which conflicts with the per-run isolation in the brief. `not settled`: whether idea-to-code has a `plannotator inbox call`-based reader for remote runs. The local skill was read only at lines 479-506.

## 5. Multi-user

- Single owner by design. Quote: "Plannotator is single player: there is no other tier" (`repo:docs/agent-guides/inbox-foundation.md:77`). The owner's Tailscale or Cloudflare identity is the only one let in.
- One Inbox per computer. One data folder, one registry, one port (`inbox-foundation.md:72-74`).
- No users, projects or accounts as a tenancy concept inside the Inbox. "Projects" are the person's repositories and folders (`inbox-machines.md`; `inbox-foundation.md`).
- Account concepts that exist are different things: Claude Code accounts on the computer (`inbox-accounts.md:3-5`, folders under `<data>/accounts/claude/<id>`), and a Plannotator sign-in (`PLANNOTATOR_ACCOUNT_URL`, `environment.md:62`). The sign-in is off unless set: `ACCOUNT_SIGN_IN_LIVE` false means signing in is off until the sign-in site is live. `not settled`: whether it is live now. The relay ties mailboxes and cloud agents to a signed-in computer from 2026-12-10 (`inbox-mobile.md` "Accounts" section). That ties relay state to a person, not a tenant.
- Several users each running their own setup works as separate computers, each with its own Inbox. Linking between them (machines) is for "a person's devices" (`inbox-machines.md:3`: "one experience across a person's devices").

## 6. Smallest upstream changes for "one hosted Inbox, many sandboxed agents, behind auth"

Each item names the code that blocks it today.

1. Trusted-identity listener for a proxy. Clone the Cloudflare door (`packages/shared/inbox/cf-access-verify.ts`, `packages/server/inbox-cf-access.ts`): accept a signed assertion from the proxy (JWKS, issuer, audience, allowlist) and dispatch as the owner through the same path as `via: "tailnet"`. Blocker today: the window's port refuses `X-Forwarded-For` and `cf-*` (`phones-security.md:37`; `cloudflare-access.md:30`), and the door dispatches only the owner and no agent route (`cloudflare-access.md:35`).
2. Agent routes on that listener. Let the agent door (`/api/inbox/agent/call`) or `/mcp` accept a cloud-agent bearer on a non-loopback listener. Blocker: `/mcp` refuses non-loopback Host and any Origin (`phones-security.md:35`); the agent door answers "this computer only, or a sealed command through the relay" (`adr/.../inbox-mobile.md` section 13 step 1); the tailnet returns `403 local_only` for it.
3. A non-relay transport for `plannotator inbox call`. Let `PLANNOTATOR_PAIRING` name an `https://` agent door, not just the relay origin. Blocker: `inbox-call-command.ts:513-519` allows only loopback doors, and `agent-pairing.ts:26-36` allows `https:` only for relay origins; version 1 strings are refused through the relay (`pairing_without_relay`, section 13).
4. Pushed wake for remote agents. The webhook wake already goes from the Inbox to the agent's service (`inbox-notifications-and-agents.md:389-405`). Blocker: none for the wake. The mod's `/api/inbox/bridge/poll` loopback long-poll is for local Claude Code only (`bridge.ts:108-109`).
5. Relay self-hosting. Publish or allow a configured relay that implements `adr/implementation/inbox-mobile.md` section 4 and the cloud-agent parts of section 13. Blocker: "The relay service itself is run by Plannotator; its code is private" (`adr/.../inbox-mobile.md:226`). `PLANNOTATOR_RELAY_URL` (`environment.md:61`) allows another URL, but nothing says a third-party relay is supported.
6. Multi-tenant data. Per-user data folders or a tenant key on threads and registry. Blocker: one `inbox.json`, one `PLANNOTATOR_DATA_DIR`, one owner (`inbox-foundation.md:72-77`). This is the largest change and the one with the most product consequences.
7. A remote data reader. Let idea-to-code's `context-inbox` read via the agent door instead of files. Blocker: `context-inbox.py:485-506` reads the data folder on disk.

## 7. Gaps and risks

- Auth gap: the Inbox has no login at its window or `/mcp` port. It trusts network position and the absence of forwarding headers (`phones-security.md:36`). Any container in the same pod network namespace, or a sidecar, reads as the owner if it does not send those headers. `not settled`: whether a Kubernetes NetworkPolicy plus loopback-only sharing would be enough.
- Proxy contradiction: `environment.md:69` (allowlist covers the Inbox) and `phones-security.md:35` (`/mcp` refuses non-loopback Host) do not match for `/mcp`. `not settled` without reading `packages/server/inbox-*` code.
- Sandbox egress: an agent sandbox with allowlisted egress needs the relay host (`relay.plannotator.ai` by default) to reach the Inbox's agent door. That is an extra allowlisted host and an outbound path from the Inbox, and the relay sees metadata (not content; sealed, `adr/.../inbox-mobile.md:226`).
- Per-run pairing: each cloud agent is a device with its own token. Per-run pairing is possible in principle (`POST /api/inbox/cloud-agents`, Remove revokes at once, `inbox-mobile.md` section 13). Its pairing string carries a bearer token and must be injected into the sandbox as a secret.
- Relay availability: pairing without the relay is version 1 and works only on the Inbox's own computer. "Until it [the relay] is [deployed], pairing gives a version 1 string" (`inbox-mobile.md` section 13, "Not yet"). Status of the hosted relay today `not settled`.
- Tailnet ownership: the owner check reads `tailscale status`; a tagged machine needs `inboxTailscaleAllow`. A Kubernetes deployment would need its own Tailscale identity model. Not settled whether upstream supports that.
- Testing gap: `tests/manual/ssh/test-ssh.sh:9` and `DOCKER_SSH_TEST.md` test the review server (`apps/hook/server/index.ts`, port 19432), not the Inbox. No upstream test shows the Inbox behind SSH, a devcontainer or a proxy.
- Version drift: the Inbox guides describe many features as "owner-approved" and "not built" in places (phones, relay, Wi-Fi). A pinned version is needed before relying on any of this. `not settled`: which release the local `plannotator` binary is.
- Not verified: Pomerium's and oauth2-proxy's header and JWT formats (external to this repo); the actual bind code of the Inbox server.

## Sources read (for the reader)

- `repo:docs/agent-guides/inbox-foundation.md` (lines 5, 64, 72-80, 92)
- `repo:docs/agent-guides/inbox-machines.md` (lines 3, 17-35)
- `repo:docs/agent-guides/inbox-phones-and-security.md` (lines 9-43, 51)
- `repo:docs/agent-guides/inbox-cloudflare-access.md` (lines 3-72)
- `repo:docs/agent-guides/inbox-notifications-and-agents.md` (lines 236-237, 389-405)
- `repo:docs/agent-guides/environment.md` (lines 59-69, 83, 85, 89-91, 179)
- `repo:docs/agent-guides/server-and-storage.md` (lines 218-222, 592-593)
- `repo:docs/agent-guides/claude-code-mod.md` (line 1839)
- `repo:docs/agent-guides/inbox-accounts.md` (lines 3-5)
- `repo:adr/implementation/inbox-mobile.md` (lines 226, 238-255, 1603-1663)
- `repo:packages/shared/inbox/registry.ts` (lines 2-12, 37, 135-178)
- `repo:packages/shared/inbox/agent-pairing.ts` (lines 17-67)
- `repo:apps/hook/server/inbox-call-command.ts` (lines 286-370, 513-519)
- `repo:apps/hook/hooks/mod/bridge.ts` (lines 7-11, 27-32, 97-109, 158)
- `repo:apps/marketing/src/content/docs/guides/remote-and-devcontainers.md` (lines 9-182)
- `repo:tests/manual/ssh/test-ssh.sh`, `DOCKER_SSH_TEST.md`, `docker-compose.yml`, `Dockerfile`
- `local: plannotator inbox --help` output (saved; lines 7, 41-43)
- `local: <home>/dev/idea-to-code/skills/context/context-inbox.py` (lines 130-148, 157-166, 479-506)

Fetched copies of the upstream files are in `<home>/.cache/claude-tmp/claude-1000/s/738740283041/scratchpad/up/` (not part of the deliverable).
