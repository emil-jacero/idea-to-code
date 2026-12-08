#!/usr/bin/env bash
# PROTOTYPE, throwaway. Second part of the runnable check: two other places
# for the hook config, after check.sh showed that agy warns on hooks/hooks.json.
# Usage: variants.sh <repo checkout> <commit>
set -u
here=$(cd "$(dirname "$0")" && pwd)
repo=$1 commit=$2
T=$(mktemp -d "${TMPDIR:-/tmp}/plugin-hooks-variants.XXXXXX")
echo "temp folder: $T"
tree() { rm -rf "$T/v"; mkdir "$T/v"; git -C "$repo" archive "$commit" | tar -x -C "$T/v"; mkdir "$T/v/hooks"; cp "$here/hooks/compaction.py" "$T/v/hooks/"; }
validate() {
  echo "--- claude plugin validate --strict"
  claude plugin validate --strict "$T/v" 2>&1 | grep -E 'hooks:|Validation'; echo "exit ${PIPESTATUS[0]}"
  echo "--- agy plugin validate --strict"
  agy plugin validate --strict "$T/v" 2>&1 | grep -E '✗|⚠|hooks [0-9]|Error'
}
echo "=== A: hooks.json at the plugin root, the place agy reads"
tree; cp "$here/hooks/hooks.json" "$T/v/hooks.json"; validate
echo "=== B: .claude-plugin/hooks.json, named by \"hooks\" in .claude-plugin/plugin.json"
tree; cp "$here/hooks/hooks.json" "$T/v/.claude-plugin/hooks.json"
jq '. + {hooks: "./.claude-plugin/hooks.json"}' "$T/v/.claude-plugin/plugin.json" >"$T/p.json" && mv "$T/p.json" "$T/v/.claude-plugin/plugin.json"
validate
mkdir "$T/out" "$T/work"; cd "$T/work" || exit 1
export CHECK_OUT="$T/out"
id=$(cat /proc/sys/kernel/random/uuid)
run() { timeout 170 claude -p --model haiku --plugin-dir "$T/v" "$@" 2>&1 | tail -c 400; echo "[exit ${PIPESTATUS[0]}]"; }
echo "--- B turn 1"; run --session-id "$id" 'This is a test. Remember the word walnut. Reply with the two letters OK and nothing else.'
echo "--- B turn 2: /compact"; run --resume "$id" --debug-file "$T/out/debug.log" '/compact'
echo "--- B hooks that ran from the plugin copy"
grep -E 'compaction\.py' "$T/out/debug.log" | sed -E 's/^[^ ]+ \[DEBUG\] //' | cut -c1-200
echo "--- B first line of the summary"; head -n 1 "$T/out/summary.md"
echo "--- B turn 3"; run --resume "$id" 'Quote word for word the line in your context that starts with CHECK-START-OK. If there is none, write NONE.'
