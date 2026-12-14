# Session names with a space, 2026-12-13

- `claude --help`: `-n, --name <name>` sets a display name for the session (shown in the prompt box and /resume); `--remote-control [name]` takes an optional name; `-r, --resume [value]` resumes by session id or name.
- `claude agents --json` lists live sessions named with spaces: PR Rewrite, Phases review: Verify, Testing optimization, Improve reporting, Ledger/Capture system.
- start_worker.py passes the name as one argv word with no shell, so a space reaches claude whole. A name with a space needs quotes only where a person types `claude --resume`.
