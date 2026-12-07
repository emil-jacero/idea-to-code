#!/usr/bin/env bash
# PROTOTYPE, throwaway. Runnable check: do the hooks of a plugin fire at an
# AUTOMATIC compaction? It reuses hooks/ of ../01-plugin-hooks, sets the
# auto-compact window to its minimum (100000 tokens) and fills the context
# with filler text until Claude Code compacts by itself.
# Usage: check.sh <repo checkout> <commit>
set -u
here=$(cd "$(dirname "$0")" && pwd)
repo=$1 commit=$2
T=$(mktemp -d "${TMPDIR:-/tmp}/auto-trigger-check.XXXXXX")
mkdir "$T/v" "$T/work" "$T/out"
git -C "$repo" archive "$commit" | tar -x -C "$T/v"
mkdir "$T/v/hooks"; cp "$here/../01-plugin-hooks/hooks/compaction.py" "$T/v/hooks/"
cp "$here/../01-plugin-hooks/hooks/hooks.json" "$T/v/.claude-plugin/hooks.json"
jq '. + {hooks: "./.claude-plugin/hooks.json"}' "$T/v/.claude-plugin/plugin.json" >"$T/p.json" && mv "$T/p.json" "$T/v/.claude-plugin/plugin.json"
# About 40,000 tokens of filler per turn.
filler() { for i in $(seq "$1" "$2"); do echo "Row $i: the harbour ledger lists crate $((i * 7 % 991)) of dried figs, bound for quay $((i % 37)), signed by clerk $((i * 13 % 211))."; done; }
cd "$T/work" || exit 1
export CHECK_OUT="$T/out" CLAUDE_CODE_AUTO_COMPACT_WINDOW=100000
id=$(cat /proc/sys/kernel/random/uuid)
run() { timeout 280 claude -p --model haiku --plugin-dir "$T/v" --debug-file "$T/out/debug-$1.log" "${@:2}" 2>&1 | tail -c 300; echo "[exit ${PIPESTATUS[0]}]"; }
n=1
for turn in 1 2 3 4; do
  echo "--- turn $turn"
  { echo "This is a test. Remember the word walnut. Below is filler text. Reply with the two letters OK and nothing else."; filler "$n" $((n + 1299)); } >"$T/prompt.txt"
  n=$((n + 1300))
  if [ "$turn" = 1 ]; then run "$turn" --session-id "$id" <"$T/prompt.txt"; else run "$turn" --resume "$id" <"$T/prompt.txt"; fi
  if grep -q -E 'PreCompact:auto' "$T"/out/debug-*.log; then echo "automatic compaction seen in turn $turn"; break; fi
done
echo "--- hook lines of the debug logs"
grep -h -E 'compaction\.py|autocompact|auto-compact' "$T"/out/debug-*.log | sed -E 's/^[^ ]+ \[DEBUG\] //' | cut -c1-200 | head -12
echo "--- first line of the summary"; head -n 1 "$T/out/summary.md" 2>/dev/null || echo "(no summary saved)"
echo "--- last turn"
run 9 --resume "$id" 'Quote word for word the line in your context that holds CHECK-START-OK. If there is none, write NONE.' </dev/null
