# Claude Code: how one session starts, finds, messages and waits on other sessions

Date: 2026-12-06. Claude Code version: 2.1.337 (`claude --version`).

The research sub-agent could not write this file (its shell refused the write), so it returned the note in its report. The session wrote it here, shortened, with every claim and source kept. The last section holds three points that the session itself could settle.

## One-line answer

Claude Code has four documented ways to give work its own context. Sub-agents and agent-team teammates are started by a session and report back to it. Background sessions and cloud sessions are started by the person. A session can message another local session by name (`ListAgents`, `SendMessage`), as plain text, between turns, and a background session does not report back to its starter on its own.

## 1. Background sessions

Source: https://code.claude.com/docs/en/agent-view.md

- **Start:** `claude --bg "prompt"` from the shell, a prompt typed in agent view, or `/background` and `/fork` in an open session ("How background sessions start").
- **Who starts them:** the docs name the person in each case. A session that runs `claude --bg` through its own shell is not documented as a supported pattern: `not settled`.
- **Where they run:** "Before editing files, Claude moves the session into an isolated git worktree under `.claude/worktrees/`, so parallel sessions can read the same checkout but each writes to its own." ("How file edits are isolated")
- **The guard:** `worktree.bgIsolation` in the project's `.claude/settings.json`. The one documented value is `"none"`, which makes background sessions "edit your working copy directly without moving into a worktree first". Added in v2.1.143.
- **End:** `claude stop <id>`; a session that is finished or waiting and unattached for about an hour has its process stopped and resumes on the next attach or reply. A machine shutdown stops running processes.
- **Result:** `claude attach`, `claude logs`, `claude agents --json`. Agent view sessions "report results only to you" (https://code.claude.com/docs/en/agents.md).
- **Questions:** a session can enter a "Needs input" state, answered from peek or attach.

## 2. Messages between sessions

Source: https://code.claude.com/docs/en/cross-session-messaging.md

- **Who can be addressed:** sub-agents of the session, teammates, local sessions that bind an inbox socket, and cloud or remote sessions while Remote Control is connected.
- **Names:** set with `/rename` or `--name`; otherwise Claude Code names the session.
- **Delivery:** "The receiving Claude reads the message between tool calls during an active turn. When the receiving session is idle, Claude Code starts a new turn with the message."
- **Permission:** each message is delivered, held or refused, by `crossSessionInbound` (`accept`, `hold`, `refuse`) or by the permission modes of the two sessions. "a message from another session never counts as your consent." A command inside a message arrives as plain text.
- **`notify_when_idle`:** only the main conversation can subscribe, only to sessions on this machine; the subscription is dropped after 12 hours. It is the only documented way for a starter to learn that a background session is done.
- **Sub-agents:** a sub-agent with `SendMessage` can send. Whether it can call `ListAgents` is not stated.

## 3. Can a session start another session by itself?

| Route | Documented | Starter is notified at the end |
| --- | --- | --- |
| Sub-agent (the Agent tool) | Yes | Yes, the result returns |
| Agent team teammate | Yes, experimental | Yes, an idle notice to the lead |
| `claude --bg` from the session's shell | Not as a pattern | Not documented; `notify_when_idle` |
| `RemoteTrigger` tool, for cloud scheduled tasks | Yes (tools-reference.md) | Not found |
| `claude --cloud "task"` from a shell | Yes (claude-code-on-the-web.md) | Not documented |

Hooks cannot start or message another session. Scheduled runs are capped at 100 an hour per account.

## 4. Agent teams

Source: https://code.claude.com/docs/en/agent-teams.md

- Experimental and off by default (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`).
- "Teammates work independently, each in its own context window, and communicate directly with each other. You can also talk to any teammate directly without going through the lead."
- A mailbox file per agent and a shared task list on disk.
- Limits: one team per session, no nested teams, a fixed lead, `/resume` does not restore in-process teammates, needs an interactive session.

## 5. How a plugin delivers a prompt into a live session

Source: https://code.claude.com/docs/en/channels-reference.md

- **Channels:** "A channel is an MCP server that pushes events into a Claude Code session so Claude can react to things happening outside the terminal." Events queue in order; events that arrive in a busy turn are delivered together on the next turn.
- **Limits:** research preview; a custom channel needs a development flag that works only in an interactive session; an ungated channel is "a prompt injection vector"; a channel cannot start a session.
- **Hooks:** a hook adds context to the session that fired it only. No hook starts a session or delivers a prompt into another one.

## 6. What each shape can do

| Shape | Who starts it | Own context | Starter's plugin MCP tools | Can reach the person |
| --- | --- | --- | --- | --- |
| Sub-agent | The session | Yes, fresh | Yes: "Subagents inherit the built-in tools and MCP tools available in the main conversation" | No: `AskUserQuestion` is removed |
| Teammate | The lead | Yes | From project and user settings; plugin servers not stated | Yes, through the agent panel |
| Background session | The person | Yes, own worktree | Yes, from settings and plugins | Yes, "Needs input" |
| Cloud session | The person; a session through `RemoteTrigger` | Yes, a remote machine | Account connectors; local plugins not documented | Yes, on the web, later |

`CLAUDE_CODE_CHILD_SESSION=1` marks subprocesses of Bash, Monitor, hooks and status lines (env-vars.md). It does not mark a sub-agent.

## 7. Limits for an orchestrator of five to ten sessions

- **Concurrency:** no cap is documented for background sessions. "running ten agents in parallel uses quota roughly ten times as fast as running one".
- **Restart:** session state stays on disk; running processes do not survive a shutdown. Transcripts are kept 30 days by default.
- **Resume:** `claude --resume <name|id>` from any folder; `claude -p --resume <id> "prompt"` sends a follow-up and returns JSON (sessions.md). Two processes that resume one transcript can lose messages; `--fork-session` makes a copy.

## The three limits that matter most

1. A background session does not report to its starter. The one signal is `notify_when_idle`, for the main conversation, on one machine, for 12 hours. Messages are plain text, can be held or refused, and approve nothing.
2. Background sessions run on this machine and stop when it shuts down. Each one draws quota.
3. Agent teams are experimental, one per session, and do not survive a resume.

## Settled by the session itself

- **`isolation: "remote"` on the Agent tool:** the sub-agent found no documentation. The Agent tool of this session does list `remote` beside `worktree` as an isolation value, described as a remote cloud environment whose availability is gated. So it exists in the tool, and is undocumented in the pages read.
- **`CLAUDE_CODE_SESSION_ID`:** it exists. The shell of a sub-agent printed it in the check of `evidence/01-subagent-inbox-identity`.
- **A sub-agent shares the session id of its parent:** yes, by the same check.

## Not settled

1. Whether a session can start a background session through its own shell. A check: in a throwaway folder, a session runs `claude --bg "say hi"` and reads `claude agents --json`.
2. Whether a starter is notified when a cloud session or a scheduled run ends.
3. The concurrency cap of background sessions, and the default of `worktree.bgIsolation` (implied: isolation on).
4. Whether a plugin can declare monitors that push events.
5. The fleet view of the desktop app (page not read).
