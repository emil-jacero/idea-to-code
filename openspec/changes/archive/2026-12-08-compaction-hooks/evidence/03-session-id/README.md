# Runnable check: the session id in the shell and in a hook

PROTOTYPE, throwaway. Evidence of the explore run `compaction-hooks`. No file here is product code.

## Hypothesis

A shell command that a Claude Code session runs sees the id of the session in `CLAUDE_CODE_SESSION_ID`, and a hook of the same session gets the same id as `session_id`.

## Setup

A headless session of Claude Code 2.1.337 on the small model, started with a session id that the check picks. A `SessionStart` hook from a settings file writes its `session_id` to a file. The session runs `printenv CLAUDE_CODE_SESSION_ID` with its shell tool. Needs `jq`. Nothing of a repo is read.

## Run

```sh
./check.sh
```

## Outcome

`output.txt` holds the output: the id given to the session, the `session_id` of the hook and the value in the shell are equal.

Not shown: the value in the shell of a sub-agent, and the value in `agy`, which sets no such variable as far as this run looked.

Hypothesis held. The three ids were equal, so a tool that a session runs from its shell can record the id that a hook of the session later gets.
