# Can a sub-agent start a sub-agent of its own?

A runnable check, run on 2026-12-13 in Claude Code, model Opus 5.5 for the session and Haiku 5.5 for the two checks. It settles the guess "in Claude Code a sub-agent cannot start a sub-agent of its own, so a verify sub-agent cannot start one fresh reader per check".

## What ran

1. **First check.** A sub-agent of the session listed its tools and started one nested sub-agent with the prompt "Reply with the single word: nested-ok".
   - Its tool list held `Agent`.
   - The call returned at once with "Async agent launched successfully" and the words "You will be notified automatically when it completes".
   - The sub-agent wrote its report before the reply came, so it never saw the reply.
2. **Second check.** A new sub-agent did the same, and was told to wait for the reply before it reported.
   - The call again returned at once with "launched".
   - The reply `nested-ok` reached the sub-agent as a message in its conversation (a hand-back from the nested agent), then as a completion notification.
   - The sub-agent waited by running a 60-second background timer; the reply came before the timer ended.
   - The `Agent` tool of the sub-agent has no option to run in the foreground: its fields are description, prompt, subagent_type, model, effort and isolation.

## Result

- The guess is **false** for this Claude Code build: a sub-agent can start a sub-agent of its own and receive its reply.
- A condition: the nested call is always in the background. A sub-agent that writes its report right after the call loses the reply. A brief that starts nested sub-agents must tell the sub-agent to wait for each reply before it reports.
- Not settled here: whether `agy` (Antigravity) lets a sub-agent start one. The kit's skills already carry a fallback for that case: the code review says "If you are already a sub-agent, apply the brief below yourself instead" (`skills/code-review/SKILL.md`, step 4).
- Not settled here: whether this holds in older Claude Code builds. The check shows the build of this session only.
