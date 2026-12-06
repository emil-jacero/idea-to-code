# 05: Remote Control in a worker session

Run on 2026-12-06 with Claude Code 2.1.337 on Linux.

## Question

Can a background Claude Code session (2.1.337) have Remote Control on from its start, with no act of the person?

## Answer

yes, by the flag

`claude --bg --name <name> --remote-control <name> "<prompt>"` started a background session that connected Remote Control by itself, before its first tool call. Nobody attached to the session, typed `/rc` or answered a question.

## Log

Session URLs and bridge session ids are replaced by `<url>` and `session_<id>`.

1. `mktemp -d`

   ```
   $HOME/.cache/claude-tmp/tmp.HsxgpqNEok
   ```

2. `claude --version`

   ```
   2.1.337 (Claude Code)
   ```

3. Variant A (flag): `env -C $HOME/.cache/claude-tmp/tmp.HsxgpqNEok claude --bg --name idea-to-code/check-rc-a --remote-control idea-to-code/check-rc-a "Run the shell command printenv CLAUDE_CODE_BRIDGE_SESSION_ID once. Reply with one line: its output, or the word empty if it printed nothing. Then stop."`

   ```
   backgrounded · 0a1c3855 · idea-to-code/check-rc-a
     claude agents             list sessions
     claude attach 0a1c3855    open in this terminal
     claude logs 0a1c3855      show recent output
     claude stop 0a1c3855      stop this session
   ```

   No refusal, no question, no trust or consent prompt.

4. `sleep 10`, then `claude agents --json --cwd $HOME/.cache/claude-tmp/tmp.HsxgpqNEok` (first read, about 15 seconds after the start)

   ```json
   [
     {
       "pid": 3297017,
       "id": "0a1c3855",
       "cwd": "$HOME/.cache/claude-tmp/tmp.HsxgpqNEok",
       "kind": "background",
       "startedAt": 1796586064043,
       "sessionId": "0a1c3855-b72f-451b-bc95-b96645b61bf6",
       "name": "idea-to-code/check-rc-a",
       "status": "idle",
       "state": "done"
     }
   ]
   ```

   The row has no field that says whether Remote Control is on.

5. `claude logs 0a1c3855` (terminal output with escape codes; the lines that matter, in order)

   ```
   $HOME/.cache/claude-tmp/tmp.HsxgpqNEok · /rc connecting…
   ❯ Run the shell command printenv CLAUDE_CODE_BRIDGE_SESSION_ID once. ...
   /rc
   /remote-control is active · Continue here, on your phone, or at <url>
   Running 1 shell command…
     ⎿  $ printenv CLAUDE_CODE_BRIDGE_SESSION_ID
   Ran 1 shell command
   ● session_<id>
   ✻ Worked for 5s · done 20:41
   ```

   - The header showed `/rc connecting…` at the start, then a green `/rc` and the notice `/remote-control is active`, before the shell command ran.
   - The URL shape is `https://claude.ai/code/session_<id>`.
   - The reply line was the value of `CLAUDE_CODE_BRIDGE_SESSION_ID`: `session_<id>`, the same id as in the URL. It was not `empty`.
   - The session ran in auto mode (`auto mode on` in the footer) and asked nothing.

6. `claude stop 0a1c3855`

   ```
   stopped 0a1c3855
   ```

7. `claude rm 0a1c3855`

   ```
   removed 0a1c3855
   ```

8. Variant B (setting for one session, `--settings '{"remoteControlAtStartup": true}'`): not run. The task ran it only if variant A did not connect or was refused. Whether the setting alone turns Remote Control on in a background session is not tested here.

9. `claude agents --json --all --cwd $HOME/.cache/claude-tmp/tmp.HsxgpqNEok`

   ```
   []
   ```

10. `rmdir $HOME/.cache/claude-tmp/tmp.HsxgpqNEok`: no output; a later `ls -d` on the folder gave `No such file or directory`.

11. `find $HOME/.claude/projects -maxdepth 2 -name "*0a1c3855*"`

    ```
    $HOME/.claude/projects/-var-home-emil--cache-claude-tmp-tmp-HsxgpqNEok/0a1c3855-b72f-451b-bc95-b96645b61bf6.jsonl
    ```

## Limits of this check

- One run, one variant. It shows that the flag works on this machine and this account, with whatever user settings were in force. The user settings were not read, so it is not shown that `remoteControlAtStartup` was off; the flag may not have been the only cause.
- The connection was seen from the session side only (the notice and the environment variable). Nobody opened the URL, so control from a phone or the web was not tested.
- The folder was a fresh `mktemp -d` folder and no trust prompt appeared in the log.

## Left behind on the machine

- No background session: `claude agents --json --all` for the folder is empty.
- The throwaway folder is removed.
- One transcript file stays, with its project folder: `$HOME/.claude/projects/-var-home-emil--cache-claude-tmp-tmp-HsxgpqNEok/0a1c3855-b72f-451b-bc95-b96645b61bf6.jsonl`. `claude rm` did not remove it, and this check did not delete it. It holds the bridge session id in the tool output.
- A Remote Control session record may remain on the claude.ai side (the session list on the web or the phone). This was not checked.
- No settings file was changed. Nothing was committed.
