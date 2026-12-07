#!/usr/bin/env bash
# PROTOTYPE, throwaway. Runnable check: a plugin that holds hooks/hooks.json.
# Usage: check.sh <repo checkout> <commit>
# Copies the tree of <commit> into a temp folder, adds hooks/ of this folder,
# runs both validators before and after, then compacts a headless session that
# loads the copy as a plugin. Writes nothing into the checkout.
set -u
here=$(cd "$(dirname "$0")" && pwd)
repo=$1 commit=$2
T=$(mktemp -d "${TMPDIR:-/tmp}/plugin-hooks-check.XXXXXX")
mkdir "$T/tree" "$T/work" "$T/out"
git -C "$repo" archive "$commit" | tar -x -C "$T/tree"
echo "temp folder: $T"

validate() {
  echo "--- claude plugin validate --strict ($1)"
  claude plugin validate --strict "$T/tree" 2>&1 | tail -n 6; echo "exit ${PIPESTATUS[0]}"
  echo "--- agy plugin validate --strict ($1)"
  agy plugin validate --strict "$T/tree" 2>&1 | tail -n 8; echo "exit ${PIPESTATUS[0]}"
}
validate "tree as committed"
cp -R "$here/hooks" "$T/tree/hooks"
validate "tree with hooks/"

cd "$T/work" || exit 1
export CHECK_OUT="$T/out"
id=$(cat /proc/sys/kernel/random/uuid)
run() { timeout 170 claude -p --model haiku --plugin-dir "$T/tree" "$@" 2>&1 | tail -c 700; echo "[exit ${PIPESTATUS[0]}]"; }
echo "--- turn 1"
run --session-id "$id" 'This is a test. Remember the word walnut. Reply with the two letters OK and nothing else.'
echo "--- turn 2: /compact"
run --resume "$id" --debug-file "$T/out/debug.log" '/compact'
echo "--- hooks that ran from the plugin copy"
grep -E 'compaction\.py' "$T/out/debug.log" | sed -E 's/^[^ ]+ \[DEBUG\] //' | cut -c1-200
echo "--- CLAUDE_PLUGIN_ROOT seen by the hook"; cat "$T/out/plugin-root.txt"
echo "--- first lines of the summary"; head -n 12 "$T/out/summary.md"
echo "--- turn 3"
run --resume "$id" 'Quote word for word the line in your context that starts with CHECK-START-OK. If there is none, write NONE.'
