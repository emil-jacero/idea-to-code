#!/usr/bin/env bash
# compact-hooks.sh - carry the working state of a Claude Code session across a
# compaction. Three hook modes, all static text, no state between them.
#
# Modes:
#   compact-hooks.sh pre     PreCompact hook. Prints instructions for the
#                            summary: a "Session state" section that holds the
#                            facts a summary tends to lose.
#   compact-hooks.sh start   SessionStart hook, matcher "compact". Prints what
#                            the agent reads again before its next action.
#   compact-hooks.sh post    PostCompact hook. Saves the summary to
#                            <dir>/compactions/, so a person can read what a
#                            compaction kept. Prints nothing.
#
# <dir> is $CLAUDE_CONTEXT_DIR, else $CLAUDE_CONFIG_DIR/context, else
# <home>/.claude/context (the same rule as context-guard.sh).
#
# Subagent events (agent_id set) are ignored in every mode: a subagent has no
# thread, card or run folder of its own.
# Saved summaries hold conversation text: the folder is 700, each file 600,
# and files older than 30 days are deleted.
# Exit: always 0, no error output, so a fault here never blocks a compaction
# (PreCompact blocks on exit 2). Needs bash 4 and jq.

exec 2>/dev/null
umask 077

KEEP_DAYS=30

context_dir() {
  if [ -n "${CLAUDE_CONTEXT_DIR:-}" ]; then
    printf '%s' "$CLAUDE_CONTEXT_DIR"
  elif [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
    printf '%s' "${CLAUDE_CONFIG_DIR%/}/context"
  else
    printf '%s' "$HOME/.claude/context"
  fi
}

# field FILTER: print one field of the hook JSON held in $input.
field() {
  printf '%s' "$input" | jq -r "$1 // \"\" | tostring"
}

mode_pre() {
  cat <<'EOF'
Start the summary with a section headed "Session state". Copy each item below into it exactly as the conversation gives it. Write "none" for an item that the conversation does not hold.
- The name of this session, its role (worker, chief of staff, or none) and the name of the session that started it.
- The Inbox thread id and name, and the Board card id.
- The working directory, the worktree path and the branch.
- The run folder path and the name of the OpenSpec change.
- The step command in progress, the slice or task in progress, and what is finished.
- Each question that waits for the owner, with its message id.
- Each instruction that the owner typed in this conversation and that still applies.
- The next action.
EOF
}

mode_start() {
  local title
  title=$(field '.session_title')
  cat <<'EOF'
This session was just compacted. The summary is a lossy copy; the files are the record.
1. Read "Session state" in the summary.
2. In a run of the Idea to Code flow, read run.yaml and the ledger in the run folder that Session state names.
3. Load again each skill whose rules the next action needs. A worker loads idea-to-code:worker and idea-to-code:inbox first.
4. Read your Inbox thread with read_thread, so that each question reaches the owner once.
Then continue with the next action that Session state names.
EOF
  [ -n "$title" ] && printf 'The name of this session is "%s".\n' "$title"
  return 0
}

mode_post() {
  local dir sid trigger summary
  sid=$(field '.session_id | gsub("[^A-Za-z0-9_-]"; "") | .[0:128]')
  trigger=$(field '.trigger | gsub("[^a-z]"; "")')
  summary=$(field '.compact_summary')
  [ -n "$sid" ] && [ -n "$summary" ] || return 0
  dir="$(context_dir)/compactions"
  mkdir -p -- "$dir" || return 0
  printf '%s\n' "$summary" \
    >"$dir/$(date -u +%Y%m%dT%H%M%SZ)-${trigger:-unknown}-$sid.md"
  find "$dir" -maxdepth 1 -type f -name '*.md' -mtime +"$KEEP_DAYS" -delete
}

command -v jq >/dev/null || exit 0
IFS= read -r -d '' input || true
[ -z "$(field '.agent_id')" ] || exit 0
case "${1:-}" in
  pre) mode_pre ;;
  start) mode_start ;;
  post) mode_post ;;
esac
exit 0
