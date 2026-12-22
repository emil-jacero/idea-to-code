# asifjahmed/claudemanager: what it is and whether it can run in Kubernetes

Research date: 2026-12-21. Method: read-only GitHub API calls and raw source reads of the default branch (`main`, HEAD `0daaaf7a`). No clone, no code run. Line numbers refer to `main` at `0daaaf7a`.

## Summary

1. The repo exists and is public: a TypeScript (Node 22+) local reverse proxy plus CLI, dashboard and daemon, MIT licence, by one individual maintainer, first released 2026-10-03 (v0.1.1 on 2026-10-04), with no activity since 2026-10-04.
2. Its purpose is to run Claude Code across two or more Claude **Max** subscriptions by routing each request to the account with the most headroom and swapping the auth token before a limit is hit.
3. Credentials are plain-file or macOS-keychain stored (Linux: `.credentials.json` mode 0600); prompts and responses are kept in plaintext SQLite; the control API has no authentication and binds to 127.0.0.1.
4. It is built for one developer's machine (macOS launchd or a Linux systemd user unit, browser-based sign-in). It has no container image, no Dockerfile, no headless login path and a localhost-only, Host-checked API. Running it in Kubernetes is possible only as a same-pod sidecar and would need its own design work; it is not a supported or tested deployment.
5. Its core feature (multi-account rotation that keeps sessions running past per-account limits) is the part most likely to matter for the Anthropic-terms question you raised. I report the code only and do not judge the terms.

## 1. What it is

- Purpose: "Run Claude Code across several Claude Max accounts as if they were one: a local proxy that routes each session to the account with the most headroom and switches before a limit hits." Source: repo description (`gh api repos/asifjahmed/claudemanager`) and README intro, https://github.com/asifjahmed/claudemanager#readme .
- Platform: a Node daemon (`cm daemon`) with a CLI (`cm`), a terminal view and a web dashboard. Requires Node ≥ 22.13 and the `claude` CLI on PATH. README, "Requirements and platforms" (https://github.com/asifjahmed/claudemanager#requirements-and-platforms). Language: TypeScript (repo metadata).
- Platforms: macOS (keychain, launchd), Linux (credential files, systemd user unit), Windows not supported. README "Requirements and platforms"; `src/cli/service/systemd.ts` line 28 (`Restart=always`).
- Licence: MIT (repo metadata; README "License", https://github.com/asifjahmed/claudemanager/blob/main/LICENSE).
- Maintainer: GitHub user `asifjahmed`, an individual account (repo owner metadata). No organisation, no contributor list beyond a few commits.
- Not affiliated with Anthropic; depends on undocumented Claude Code internals that "may change" (README top block; SECURITY.md "Not affiliated with Anthropic").
- Maturity (from the GitHub API, read 2026-12-21):
  - created 2026-10-03; last push 2026-10-04 (about 11 weeks before this research, no later commits).
  - 10 commits on the default branch (`gh api repos/asifjahmed/claudemanager/commits`).
  - releases: v0.1.0 (2026-10-03), v0.1.1 (2026-10-04); both non-prerelease.
  - 12 stars, 2 forks, 5 open issues (features and a Windows request; `gh api .../issues`). Issues #5 and #6 were closed quickly; no issue in the list reports a credential or security problem.
  - CHANGELOG.md says "First public release" for 0.1.0 (https://github.com/asifjahmed/claudemanager/blob/main/CHANGELOG.md).

## 2. What "manage subscriptions" means in code

- Multiple accounts: each account has its own config dir and its own login (`cm accounts add work`, `cm accounts add personal`, one login each). README "Quick start". Reusing `<home>/.claude` is also allowed (`--config-dir <home>/.claude`). README "Quick start".
- Usage tracking: the poller calls the OAuth usage endpoint `https://api.anthropic.com/api/oauth/usage` with a Bearer token (`src/core/claude-internals.ts` line 18; README "Undocumented internals"). Every proxied response's `anthropic-ratelimit-unified-*` headers also update the account (README "How routing works", "Live numbers").
- Routing and switching: `src/core/router.ts`. Thresholds decide when to *prefer* another account (`threshold` 90%, `weeklyThreshold` 97%, README "Configuration" table). The router keeps a session on its account and moves it when the account is over threshold or the "perishable" rule fires (`router.ts` around lines 149–225; the `maxMovesPerMinute` and 30-second proactive rule are in the README "Resilience"/"How routing works" sections).
- Rate-limit handling: a 429 whose headers say `rate_limited` marks the account exhausted until its reset and retries on the next account (README "How routing works", "Genuine limit hits"). Confirmed by `router.ts` line 53 (`exhausted` state).
- Token swap on the wire: `src/daemon/proxy.ts` lines 74–83 build upstream headers; line 81 sets `authorization` to `Bearer ${token}` and line 82 deletes `x-api-key`. The proxy does not change request bodies, except the optional model fallback (README "Model fallback (off by default)"; SECURITY.md "What it does on the wire").
- Long-lived tokens: `claude setup-token` tokens are stored and used for traffic in preference to the stored login (`src/core/inference-token.ts` line 10–11; README "Optional: long-lived tokens").
- Attaching Claude Code sessions to the proxy: `cm route on` writes `ANTHROPIC_BASE_URL` routing into `<home>/.claude/settings.json`; `cm route off <account>` writes that account's long-lived token as `CLAUDE_CODE_OAUTH_TOKEN` there (README "Quick start" paragraph on the dashboard control and `cm route`).

## 3. Credential storage and security posture

- Logins: macOS keychain, service per config dir (`src/core/credentials.ts` lines 51–53 use the `security` CLI; line 81 selects the keychain only on `darwin`). Elsewhere, `<config dir>/.credentials.json` written mode 0600 (`credentials.ts` lines 108–111, `writeFileSync(tmp, text, { mode: 0o600 })`). Source: SECURITY.md "What this tool holds".
- Long-lived tokens: keychain on macOS, otherwise `<home>/.claudemanager/tokens/` mode 0600 (`src/core/inference-token.ts` line 12; `inference-token.ts` file write around line 80).
- No encryption at rest beyond the OS keychain and file modes. Prompts and responses are stored in plaintext SQLite `<home>/.claudemanager/claudemanager.db`, mode 0600, and include file contents Claude Code read (SECURITY.md "Every prompt and response"; README "Security and privacy").
- Control API and dashboard: bind to `127.0.0.1` by default (`src/daemon/server.ts` line 397, `host = "127.0.0.1"`). They have no authentication. A Host/Origin check accepts only `127.0.0.1`, `localhost` or `[::1]` (`src/daemon/api.ts` lines 133–139). SECURITY.md says: "Do not run this on a shared host."
- Logging: `log.bodies` defaults to `lastTurn` since 0.1.1 (CHANGELOG.md 0.1.1; `log.bodies none` available, README "Configuration").
- Vulnerability reporting: private advisory or maintainer email (SECURITY.md "Reporting a vulnerability").

## 4. API, headless mode, container, Kubernetes

- Has an HTTP API: `/api/state`, `/api/route`, `/api/accounts`, `/api/wait`, `/api/advice`, webhooks and an SSE stream (`src/daemon/api.ts` lines 158–545; README "For applications built on cm"). The inference path is `/v1/*` on port 4141 (README diagram).
- Headless: the CLI runs as a daemon; sign-in and setup-token run the `claude` CLI on the daemon's host and open a browser (README "Observability", dashboard paragraph). A first login on a server therefore needs a browser on that host or a manual `claude setup-token` elsewhere, then `cm accounts set-token` (README "Optional: long-lived tokens"). Not settled whether `setup-token` works fully headless in a container.
- Service install: launchd (macOS) or a systemd user unit (`src/cli/service/systemd.ts`, `Restart=always` at line 28). No system-wide or Kubernetes manifest.
- Container image or Dockerfile: none in the tree (`git/trees/main?recursive=1` lists no Dockerfile, no Helm chart, no k8s manifest).
- State: `<home>/.claudemanager` (or `CLAUDEMANAGER_HOME`), SQLite plus config JSON (README "Configuration").
- Kubernetes sketch that the code would allow (not tested, not settled): run `cm daemon` as a sidecar in the same pod as each sandbox, set the sandbox's `ANTHROPIC_BASE_URL=http://127.0.0.1:4141`, so the sandbox only sees the loopback proxy and never holds the account tokens. The Host header check would then pass, because the sandbox calls `127.0.0.1:4141`.
- Blockers for a shared, separate-service deployment:
  - An Ingress or Service call carries a non-loopback Host header and is refused (`api.ts` 133–139).
  - Binding to `0.0.0.0` would expose an unauthenticated API that returns the request log and prompts (SECURITY.md).
  - Account logins are created by a browser flow on the daemon host (README "Quick start").
  - Credentials sit in files or the macOS keychain; there is no Kubernetes Secret integration (`credentials.ts` lines 51–111).
  - Single process, single SQLite database, no horizontal scaling; the poller and router keep in-memory state (`src/daemon/poller.ts`, `router.ts`).

## 5. Features that bear on Anthropic's consumer terms (code only, no judgement)

- Multi-account rotation to keep sessions running when one account is near a limit: `router.ts` (switch on thresholds, soonest-reset-first ranking), README "How routing works".
- Fail-open to the caller's own login when no managed account is usable: `proxy.ts` lines 382–384 and 388/594 (`upstreamHeaders(req, null)` passthrough), README "Resilience".
- Mid-conversation account switching for an open session: README "Switching an account mid-conversation re-writes that session's prompt cache once".
- Model fallback that rewrites the request body's model when a family has no pooled headroom (`cm config set modelFallback.fable ...`, README "Model fallback (off by default)"; the only body edit, per SECURITY.md).
- "Concentrate" routing that fills one unused account at a time to make a one-time free reset worth more (README "Promotions").
- Long-lived tokens used for traffic from several accounts (README "Optional: long-lived tokens").
- The README and SECURITY.md both state that whether rotating between subscriptions you own is acceptable is the user's call.

## 6. Gaps and risks

- Unofficial dependency: every OAuth endpoint, client ID (`claude-internals.ts` line 14: `OAUTH_CLIENT_ID`), usage URL and rate-limit header is undocumented and may change; `cm doctor` checks them (README "Undocumented internals"). Breakage is expected after Claude Code updates, not a remote possibility.
- Refresh-token fragility: single-use refresh tokens; a lost refresh response can kill a login, which needs `cm accounts login` again (README "Resilience"; `credentials.ts` lines 144–168, 120 s timeout).
- No authentication on the local API; plaintext prompt logs (SECURITY.md).
- Young and thin: 10 commits, 2 releases in one day, 12 stars, one maintainer, no activity for about 11 weeks at the time of research. No evidence of production use or security review (not settled).
- Platform: no Windows; Linux only as a user unit. No Kubernetes, container or multi-tenant support.
- Ops: no tests were run by me (not allowed: no run of code). The repo's `npm test` is said to use a fake upstream (README "Development"); not verified.
- Licence is MIT, so forking is allowed; that does not remove the ToS question in section 5.

## Answer to the owner's question

It is a single-user, desktop-oriented proxy that rotates one person's several Claude Max logins; it can be wrapped in a same-pod sidecar in Kubernetes to give sandboxed Claude Code sessions a routed token, but as published it is not a server-side credential service: its API has no auth, it binds to loopback and it expects a browser login on its own host. Whether that rotation is permitted under Anthropic's terms is not judged here (`not settled`).

## Sources

- Repo: https://github.com/asifjahmed/claudemanager
- README: https://github.com/asifjahmed/claudemanager/blob/main/README.md
- SECURITY.md: https://github.com/asifjahmed/claudemanager/blob/main/SECURITY.md
- CHANGELOG.md: https://github.com/asifjahmed/claudemanager/blob/main/CHANGELOG.md
- CLAUDE.md (dev rules): https://github.com/asifjahmed/claudemanager/blob/main/CLAUDE.md
- LICENSE: https://github.com/asifjahmed/claudemanager/blob/main/LICENSE
- Source files cited (main, 0daaaf7a): `src/core/credentials.ts`, `src/core/claude-internals.ts`, `src/core/inference-token.ts`, `src/core/router.ts`, `src/daemon/proxy.ts`, `src/daemon/server.ts`, `src/daemon/api.ts`, `src/cli/service/systemd.ts`, all under https://github.com/asifjahmed/claudemanager/blob/main/
- Issues: https://github.com/asifjahmed/claudemanager/issues
- Releases: https://github.com/asifjahmed/claudemanager/releases
