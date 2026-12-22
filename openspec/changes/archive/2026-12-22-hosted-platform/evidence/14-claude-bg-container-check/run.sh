#!/bin/sh
# Owner runs: CLAUDE_CODE_OAUTH_TOKEN=... sh run.sh   (token only in the environment)
HERE=$(cd "$(dirname "$0")" && pwd)
OUT="$HERE/outcome.txt"
NAME=proto-claude-bg-run
IMG=proto-claude-bg
if [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ]; then
  echo "FAIL: CLAUDE_CODE_OAUTH_TOKEN is not set. Create one with 'claude setup-token' and export it, then run again." >&2
  exit 2
fi
FAILS=0
: > "$OUT"
say() { echo "$*"; echo "$*" >> "$OUT"; }
res() { # name, ok(0/1), note
  if [ "$2" = 0 ]; then say "PASS  $1  $3"; else say "FAIL  $1  $3"; FAILS=$((FAILS+1)); fi
}
cleanup() { docker rm -f "$NAME" >/dev/null 2>&1; }
trap cleanup EXIT INT TERM
cleanup

echo "building image (cached)..."
docker build -q -t "$IMG" "$HERE" >/dev/null || { say "FAIL  build"; exit 1; }
say "date: $(date -u +%FT%TZ)  claude: $(docker run --rm "$IMG" claude --version)"

# token passed by name only; docker reads it from the environment
docker run -d --init --name "$NAME" -e CLAUDE_CODE_OAUTH_TOKEN "$IMG" sleep 600 >/dev/null || { say "FAIL  container start"; exit 1; }
dx() { docker exec "$NAME" sh -c "$1"; }
# scrub the token from anything we print or save
scrub() { sed "s|$CLAUDE_CODE_OAUTH_TOKEN|<token>|g"; }

PROMPT='Reply with the single word READY, then list the slash commands whose names start with idea-to-code: and the names of the MCP servers you have.'
START=$(docker exec "$NAME" claude --bg --name proto-check "$PROMPT" 2>&1 | scrub)
echo "$START"; echo "--- claude --bg output ---" >> "$OUT"; echo "$START" >> "$OUT"
if echo "$START" | grep -qiE "error|not trusted|refus|not logged|invalid"; then STARTED=1; else STARTED=0; fi

snap() { dx 'claude agents --json --all 2>&1' | scrub; }
STATE=""; i=0; JSON=""
while [ $i -lt 18 ]; do   # 18 x 5s = 90s
  JSON=$(snap)
  STATE=$(echo "$JSON" | python3 -c 'import sys,json
try:
  d=json.load(sys.stdin)
  d=d if isinstance(d,list) else d.get("sessions",d.get("agents",[]))
  print(",".join(str(x.get("state"))+"/"+str(x.get("status")) for x in d))
except Exception as e: print("unparsed")' 2>/dev/null)
  case "$STATE" in *done*|*failed*|*stopped*|*blocked*) break;; esac
  i=$((i+1)); sleep 5
done
say "state after $((i*5))s: $STATE"
echo "--- agents json ---" >> "$OUT"; echo "$JSON" >> "$OUT"

TR=$(dx 'f=$(ls -t $HOME/.claude/projects/*/*.jsonl 2>/dev/null | head -1); [ -n "$f" ] && tail -c 6000 "$f"' | scrub)
echo "--- transcript tail ---"; echo "$TR"
echo "--- transcript tail ---" >> "$OUT"; echo "$TR" >> "$OUT"
AUTHERR=$(echo "$TR" | grep -o 'API Error: [^"]*' | head -1)
[ -n "$AUTHERR" ] && STARTED=1
case "$STATE" in "" ) res started 1 "no session listed";; *failed*|*unparsed*) res started 1 "state $STATE";; *) res started "$STARTED" "state $STATE ${AUTHERR}";; esac
case "$STATE" in *blocked*|"") res no-prompt-hang 1 "blocked or no session after 90s ${AUTHERR}";; *working*) res no-prompt-hang 1 "still working after 90s (unclear)";; *) res no-prompt-hang 0 "state $STATE";; esac

PL=$(dx 'claude plugin list 2>&1' | scrub)
echo "--- plugin list ---" >> "$OUT"; echo "$PL" >> "$OUT"
if echo "$PL" | grep -q "idea-to-code@idea-to-code" && echo "$PL" | grep -q "plannotator@plannotator" && echo "$TR" | grep -q "idea-to-code:"; then
  res plugins-loaded 0 "listed and named in the session"
else
  res plugins-loaded 1 "see plugin list and transcript in outcome.txt"
fi

sleep 30
SUP=$(dx 'claude daemon status 2>&1' | scrub)
JSON2=$(snap)
echo "--- daemon status after 30s ---" >> "$OUT"; echo "$SUP" >> "$OUT"; echo "$JSON2" >> "$OUT"
if echo "$SUP" | grep -qi "not running" || echo "$JSON2" | grep -qiE '"state": *"(failed|stopped)"' ; then
  res still-alive 1 "supervisor or session gone"
elif [ -z "$JSON2" ] || [ "$JSON2" = "[]" ]; then
  res still-alive 1 "no session listed"
else
  res still-alive 0 "supervisor reachable, session listed"
fi
say "result: $([ $FAILS = 0 ] && echo PASS || echo "FAIL ($FAILS)")"
[ $FAILS = 0 ]
