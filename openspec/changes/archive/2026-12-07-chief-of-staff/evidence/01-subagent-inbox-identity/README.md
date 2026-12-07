# 01: Sub-agent Inbox identity

Run on 2026-12-06, by a sub-agent that the parent session started with the Agent tool.

## Answer

`shared identity`: the sub-agent has the Inbox tool (after a tool search), and its calls carry the parent's session id `0f43cd42-180e-465d-8d6f-2c84b8ef216b`, so the Inbox cannot tell the worker from the parent.

## Question

When a sub-agent inside a Claude Code session calls the Plannotator Inbox tool, does it have the tool at all, and does it carry the identity of the session that started it?

It matters because a design for a router of sub-agents rests on whether a worker's Inbox calls show as the parent session's or as a stranger's.

## What was done

1. Looked for the tool in the sub-agent's tool list.
2. Loaded its schema with a tool search.
3. Called `card list` and `read_thread` with the default filter (`asked_by` not set, which means "me").
4. Called both again with `asked_by: "anyone"` as a control, to prove that the default filter is applied and is not a list of everything.
5. Read the session variables of the sub-agent's shell.

All calls were read-only. No message was sent, no card was changed. The shell fallback (`plannotator card list --json`) was not run, because the tool was present.

## Results

### 1. Is the tool there?

Present after a search, not at once.

- `mcp__plannotator__plannotator_inbox` was in the list of deferred tools at the start: its name was known, its schema was not loaded, and a direct call would have failed.
- `ToolSearch` with `select:mcp__plannotator__plannotator_inbox` returned the full schema. After that the tool was callable.
- The session reminder "Plannotator Inbox is on: ... send it with mcp__plannotator__plannotator_inbox send_message" reached the sub-agent too.

### 2. `action: "card", op: "list"` (default filter)

```
Your 1 card in idea-to-code (done and dropped left out).
- crd_01M9636AZQGA47NX6WE7CYBQ7R · "Chief of staff explore" · In progress · ... · threads msg_01M9635RPHS8051TX0NX3RJYFG · agent Claude Code (0f43cd42-180e-465d-8d6f-2c84b8ef216b)
```

This is the parent's card, shown as "Your" card.

### 3. `action: "read_thread", limit: 5` (no id, default filter)

```
1 thread in idea-to-code.
- msg_01M9635RPHS8051TX0NX3RJYFG · "I want to start a new idea-to-code explore session" · name "Chief Of Staff" · waiting · 6 messages · 1 open question: ... · steps 2/4
```

This is the parent's thread, and the only one listed.

### 4. Control: the same two calls with `asked_by: "anyone"`

```
All 16 cards in idea-to-code (done and dropped left out).
```

The 16 cards belong to four agent session ids: three others (`7a34bde2-...`, `96962c2d-...`, `f4c29f79-...`) and `0f43cd42-...`. Only one card carries `0f43cd42-...`: the card of step 2.

```
7 threads in idea-to-code, showing 5.
```

So the default filter is a real "mine" filter: it cut 16 cards to 1 and 7 threads to 1, and the one left is the parent's in both cases.

### 5. Session variables in the sub-agent's shell

```
CLAUDE_CODE_SESSION_ID=0f43cd42-180e-465d-8d6f-2c84b8ef216b
PLANNOTATOR_SESSION_TAG=claude-code:0f43cd42-180e-465d-8d6f-2c84b8ef216b
CLAUDE_CODE_CHILD_SESSION=1
PLANNOTATOR_INBOX_TOOL=1
```

The session id is the same one the card names as its agent. `CLAUDE_CODE_CHILD_SESSION=1` is the only sign of a child that was seen. It was not checked whether the parent's shell has that variable too, so it is not proven to mark a sub-agent.

## What this settles

- A sub-agent started with the Agent tool can use the Inbox tool, after one tool search.
- The Inbox sees the sub-agent as the parent session. There is no id of the sub-agent in any result.
- So a worker's Inbox calls show as the parent's, not as a stranger's.

## What this does not settle

- **Writes.** No write was made. That a worker's `send_message` joins the parent's open thread, and that a worker's `card say` or `card move` changes the parent's card, follows from the shared session id and from the tool's text ("Without it, your messages join your session's open thread"), but it was not run.
- **Replies.** The tool says the person's reply "arrives in this session by itself once it is idle". With one shared session id, the reply most likely goes to the parent and not to the worker that asked. Not tested.
- **Telling workers apart.** Since all workers share one id, the Inbox gives no way to see which worker sent a message. A router that needs this must put it in the message or the thread name itself.
- **Other ways to start a worker.** One sub-agent was tested, started in the same worktree. An agent type with a narrow tool list, a worker with `isolation: "remote"`, and a separate `claude` process were not tested.
- **How the tool learns the session.** The results agree with `PLANNOTATOR_SESSION_TAG`, but it was not proven that the tool reads that variable.
