# Scratch Inbox check (runnable check, 2026-12-06)

Question: can tests run the real plannotator 0.29.17 against a scratch Inbox, with no write to the owner's Inbox, and record an answer there?

Verdict: yes, with one internal dependency.

- `plannotator inbox call` talks over HTTP to one Inbox server per data dir. With `PLANNOTATOR_DATA_DIR=<scratch>/data` a call starts its own server on its own port (36533 in the run); the owner's server (port 36223) was not reached.
- Setup: a one-time `plannotator inbox --no-open` under `timeout` writes the `turned-on` marker; `inbox call` then auto-starts the server. End each run with `plannotator inbox stop` for the scratch dir.
- Environment used: `PLANNOTATOR_DATA_DIR`, `HOME=<scratch>/home`, `PLANNOTATOR_INBOX_CONNECT=0`, `PLANNOTATOR_INBOX_TAILSCALE=0`; unset `PLANNOTATOR_SESSION_TAG`, `CLAUDE_CODE_SESSION_ID`, `CLAUDE_CODE_SESSION_ATTENDED` (else `session_mismatch`).
- `send_message` and `read_thread` work as documented (files send1.json, send1.out, read1.json, read2.json). The project is created from `project_path`; nothing is registered first.
- Recording a person's answer has no documented CLI or endpoint. It works through the Inbox window's internal HTTP API on the scratch server: `POST /api/inbox/messages/<id>/picks` (a full QuestionAnswer v1 record and the question's current `revision`), then `POST /api/inbox/messages/<id>/reply` (files pick1.json, reply1.json). This depends on internals and may change between versions.
- Real Inbox: no file of `<home>/.plannotator/inbox` holds the scratch message id or text (checked again by the session). The before/after diff shows only writes of other live sessions.
- Costs: a server process per test run, start-up timing, a port read from `inbox status --json`, a pinned plannotator version, and a skip where plannotator is not installed (CI).
Raw command output of this side step is not kept in the repo: it held local paths and private data.
