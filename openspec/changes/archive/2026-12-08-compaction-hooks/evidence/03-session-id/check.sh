#!/usr/bin/env bash
# PROTOTYPE, throwaway. Runnable check: is the session id that a shell command
# of a Claude Code session sees (CLAUDE_CODE_SESSION_ID) the same id that a
# hook of that session gets as session_id?
# Usage: check.sh
set -u
T=$(mktemp -d "${TMPDIR:-/tmp}/session-id-check.XXXXXX")
mkdir "$T/work"; cd "$T/work" || exit 1
cat >"$T/settings.json" <<JSON
{"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "jq -r .session_id > '$T/hook-session-id.txt'", "timeout": 10}]}]}}
JSON
id=$(cat /proc/sys/kernel/random/uuid)
timeout 170 claude -p 'Run this shell command with the Bash tool and reply with its output and nothing else: printenv CLAUDE_CODE_SESSION_ID' \
  --model haiku --settings "$T/settings.json" --session-id "$id" --allowedTools 'Bash(printenv:*)' </dev/null >"$T/shell-session-id.txt" 2>&1
h=$(tr -d '[:space:]' <"$T/hook-session-id.txt"); s=$(grep -o -E '[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}' "$T/shell-session-id.txt" | head -n 1)
echo "id given to the session: equal to the hook's session_id: $([ "$id" = "$h" ] && echo yes || echo no)"
echo "id given to the session: equal to the shell's CLAUDE_CODE_SESSION_ID: $([ "$id" = "$s" ] && echo yes || echo no)"
echo "hook's session_id equal to the shell's CLAUDE_CODE_SESSION_ID: $([ -n "$h" ] && [ "$h" = "$s" ] && echo yes || echo no)"
