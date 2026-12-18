# Prototype: do hooks cover the capture moments?

Run 2026-12-12 with Claude Code 2.1.346, headless (`claude -p`, `--model haiku`), 7 runs, in `scratch-repo/` (a throwaway git repo here; hooks only in its own settings, copied to `settings_all.json`). Nothing outside this folder was edited. Evidence words: **tested** = ran here; **docs** = code.claude.com/docs/en/hooks (fetched, first 100k of 305k characters); **prior** = `openspec/changes/archive/2026-12-07-run-ladder/evidence/04-capture-mechanisms/README.md`; **unknown** = no source.

## Table

| Moment | Event | Fires? | Can add context? | Can write a record? | Notes |
|---|---|---|---|---|---|
| 1a Owner message typed | `UserPromptSubmit` | tested (headless prompt) | Yes, tested: model repeated `HOOKTOKEN-UserPromptSubmit-7QX41` | Yes (hook is a shell command; stdin has `prompt`, `session_id`, `transcript_path`, `prompt_id`) | No matcher; the hook must tell owner text from other prompts itself |
| 1b Inbox reply submitted by a plugin | `UserPromptSubmit` | prior: yes, 13 transcript records with origin `plugin`/`plannotator`; docs say the plugin submit call runs these hooks. Not re-run: needs a live Inbox and a plugin mod | As 1a | As 1a | "Send now" into a running turn is a session-append row, not a prompt: unknown, inferred no hook. Also no wake in `-p` |
| 1c Prompt the harness itself makes | `UserPromptSubmit` | tested: a background sub-agent's finish fired it with a `<task-notification>` prompt | - | - | The hook must filter these out (docs: it also fires on turns Claude starts itself) |
| 2 Before compaction | `PreCompact` (`manual`/`auto`) | tested with `/compact` in headless on a resumed session; fires even when "Not enough messages to compact" | Plain stdout becomes summary instructions (docs; the plugin already uses it). No `additionalContext` | Yes. Stdin has `trigger`, `custom_instructions`, `transcript_path` | Can block compaction (exit 2). `auto` trigger not tested, docs only |
| 2b After compaction | `PostCompact` + `SessionStart` matcher `compact` | tested both | `SessionStart` yes (docs); PostCompact no. PostCompact stdin has `compact_summary` | Yes | Delivery of a rule after compaction goes through `SessionStart`/compact |
| 3 End of session | `SessionEnd` (reason `other` in `-p`; docs: `clear`, `resume`, `logout`, `prompt_input_exit`, `other`) | tested | No | Yes, tested: a 4 s hook ran to completion in headless | Docs: all SessionEnd hooks share a 1.5 s budget, cannot block. The 4 s survival was headless only; interactive exit not tested. Also `Stop` fires at each turn end (tested) and can add context or block (docs) |
| 4 Sub-agent finishes | `SubagentStop` | tested (general-purpose agent via Agent tool) | Docs: `additionalContext` at end of turn, can block | Yes. Stdin has `agent_id`, `agent_type`, `agent_transcript_path`, `last_assistant_message`; `SubagentStart` also fires | A SubagentStop with empty `agent_type` also fired during `/compact` (the summarizer). Filter it |
| 5 Around a file edit | `PreToolUse`, `PostToolUse` (matcher `Edit\|Write`) | tested for Edit | Yes both, tested: model repeated `HOOKTOKEN-PreToolUse-7QX41` and `-PostToolUse-`. Pre can also deny | Yes. Stdin has `tool_name`, `tool_input` (Post adds `tool_response`) | Matcher is the tool name. A Bash `sed` edit is not matched; `FileChanged` (tested, fires, literal file names only, no context) is the catch-all. Also `PostToolBatch` fires per batch |

Other events fired and useful: `SessionStart` (`source`: startup/resume/compact), `InstructionsLoaded`, `Stop` (has `last_assistant_message`), `PostToolBatch` (has `tool_calls`). The docs list many more (`SubagentStart`, `PostToolUseFailure`, `Interrupt`, `TaskCompleted`, `PreModelSwitch`, `MessageDisplay` and others). Not tested: `Notification`, `StopFailure`, `Elicitation`.

## Latency (hook that calls `claude -p --model haiku`, one-word classification of the prompt)

| Run | Hook time | Whole session wall time |
|---|---|---|
| Baseline, no hook | - | 6.1 s |
| `UserPromptSubmit`, synchronous | 1.98 s, 1.87 s | 8.0 s, 8.4 s (about +2 s) |
| `UserPromptSubmit`, `"async": true` | 1.75 s (ran in background) | 6.2 s (no added wait) |

Notes: a nested `claude -p` costs about 2 s with haiku. Wall times are noisy (about ±1 s), one run each, so read them as "about 2 s sync, about 0 async". The `UserPromptSubmit` default timeout is 30 s, command hooks 600 s (docs). Async hooks are command-only (docs): `async: true` does not block; `asyncRewake: true` wakes Claude on exit 2 and shows stderr/stdout as a system reminder. An async hook cannot return context for the same turn. Docs also offer `type: "prompt"` (single-turn model call, default 30 s, `model` field) and `type: "agent"` (experimental, 60 s) as built-in ways to run a small model without a script. Not tested.

## agy (Antigravity), docs only (from prior research, not re-fetched)

- Hooks exist and a plugin can ship them: `hooks.json` at the plugin root, `.agents/hooks.json`, or `<home>/.gemini/config/hooks.json`.
- Events: `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop`. No `SessionEnd`, `PreCompact`, `SubagentStop` or a prompt-submit event are named.
- Every event carries `lastUserInput` and `transcriptPath` (prior).
- Unknown: whether any event can add context; what a `PostToolUse` of `call_mcp_tool` holds in `args`; whether the Inbox reply (arrives "as a message from the system") shows in `lastUserInput`; how compaction is handled; sub-agent events. Nothing here was run.

## Verdicts

| Moment | Verdict | Why |
|---|---|---|
| 1a Typed owner message | Holds | Fires, adds context, can write; tested |
| 1b Inbox reply | Holds with limits | Fires for a submitted plugin prompt (prior, transcripts), not re-run here; "Send now" and `-p` runs are not covered; the hook must recognise the wake's first line |
| 2 Before compaction | Holds | Tested end to end; stdout steers the summary; no `additionalContext` form |
| 3 End of session | Holds with limits | Fires; record writing works; interactive budget is 1.5 s total (docs), so only a fast write fits. Sessions killed hard (crash, kill) are not covered. `Stop` per turn is the safer anchor |
| 4 Sub-agent finishes | Holds | Tested; has the final message and the transcript path |
| 5 Edit moment | Holds with limits | Fires and injects, tested for Edit; Bash edits slip past the matcher. Pre-edit injection works for rule delivery |
| Small model in a hook | Holds with limits | About 2 s per call; fine async or on rare events, costly sync on every prompt |
| agy | Fails to be known | Only partial docs; no tested path. Treat as "Stop and tool hooks maybe" |

## What the design must do

1. Capture on `UserPromptSubmit` with a fast script (append the prompt text and ids to the ledger, no model call). Keep it sync only if it takes milliseconds; put any model classification in an `async` hook or defer it to `Stop`.
2. Filter in the script: skip prompts that begin with `<task-notification>` and other harness prompts; accept the Inbox wake by its first line `Plannotator Inbox: ...`. Do not rely on an event matcher (none exists).
3. Do not rely on `SessionEnd` alone: its budget is 1.5 s shared in an interactive session. Flush at `Stop` (every turn), `PreCompact` and `SubagentStop`, and keep `SessionEnd` as a last cheap flush.
4. Use `SubagentStop` (with `last_assistant_message`) to record sub-agent decisions; ignore the empty-`agent_type` stops from compaction.
5. Deliver rules at the edit with `PreToolUse` matcher `Edit|Write|MultiEdit|NotebookEdit` and `additionalContext` (cap 10,000 characters); add `FileChanged` or a `PostToolUse` Bash check if edits through the shell matter.
6. Use `PreCompact` stdout to tell the summary what to keep; use `SessionStart` matcher `compact` to re-inject after.
7. For agy, build on `Stop` and `PostToolUse` only after a real test; keep the pull from the Inbox (prior research) as the fallback that needs no hooks.
8. Re-test live in an interactive session before building: the Inbox wake hook (1b), the 1.5 s SessionEnd budget and `auto` compaction were not run here.

## Files

`scratch-repo/` (throwaway repo, `log_hook.py`, `slow_hook.py`, `se.py`), `settings_all.json` (the hooks registered), `s_sync.json`, `s_async.json`, `s_full.json`, `hooks.log` (last run), `latency.log`, `se.log`.
