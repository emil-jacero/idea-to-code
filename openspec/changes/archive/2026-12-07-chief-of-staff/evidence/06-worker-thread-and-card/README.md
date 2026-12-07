# A worker session in a thread and on a card of another session

Date: 2026-12-06. Claude Code 2.1.337, Plannotator 0.29.17.

## The question

The wiring that the owner picked needs three things of a worker session:

1. It joins a thread that another session opened, by the name of the thread.
2. It writes on a Board card that another session made.
3. The owner's reply to the worker's message wakes the worker, and not the session that opened the thread.

## What was run

1. The session of this run (id `0f43cd42`) opened a thread named `Wiring check` and made a card `Wiring check` linked to it.
2. From its shell, it started a second session with `claude --bg --name idea-to-code/check-thread "<prompt>"`. The answer was `backgrounded · 24fe68cc · idea-to-code/check-thread`.
3. The prompt told the second session to send one message with `thread` set to `Wiring check` and no `reply_to`, and then to call `card` with `op: say` on the card of the first session.

The output was read with `claude logs 24fe68cc`.

## What it showed

| Point | Result |
| --- | --- |
| Join a thread by name | Yes. The send answered with the thread id of the thread that the first session opened, `msg_01M96EM7GAJAM41436GN1179J2`. |
| Write on another session's card | Yes. `card say` answered `Updated:` with the new text. The card still names the first session as its agent. |
| The tool calls ran with no question to the person | Yes. The session was in auto mode and no permission prompt showed. |
| The reply wakes the worker | See the last section. |

The Inbox also told the worker: "You have not read this thread in this session; its subject is ...". That is a notice, and the message was sent.

## Side facts

- The worker ran on the default model of the machine (Opus 5.5, high effort), not on the model of the session that started it. A start line that wants a model must name it.
- The worker's working folder was the folder of the shell that started it: here the worktree of the first session.
- The worker held about 48k tokens of context before its first tool call.

## Limits

- One run. The check did not try `card move`, `card create` with a thread of another session, or a second worker in the same thread.
- The worker joined by the name of the thread. A thread with no name was not tried.

## The reply

The owner answered the worker's question at 19:57Z (`msg_01M96EX783PARAJ8ZJN1C8GM5Z`). Read from the thread with `read_thread`:

- **The worker was woken.** Seconds later the thread held the worker's next message, "the worker session got this reply" (`msg_01M96EXB3DKTFKPV4NFVN5JGD1`), as its prompt told it to send on a reply.
- **The session that opened the thread was not woken.** No message headed `Plannotator Inbox: Wiring check` arrived in the first session. It learned of the reply only when it read the thread.

So a reply goes to the session that wrote the message it answers, also in a thread that another session opened.

## How the Inbox lists a worker

Seen by the owner in the Agents list of the Inbox window on 2026-12-06, and read from `agent-faces.json` in the data folder of the Inbox:

- A session that the owner named by hand shows under that name (for example "I2C: Chief Of Staff").
- The test worker, whose session name was `idea-to-code/check-thread`, showed as "Wiring check": the name of its thread.
- A worker that had opened no thread yet, with the session name `idea-to-code/wider-research-rule`, showed as "idea-to-code".

So the list does not show the session name as it was set. This is read from three rows, not from the code of the Inbox: whether "idea-to-code" is the project name or the session name cut at the slash is not settled.

### Second look, after the worker had opened its thread

A second screenshot of the owner, of the thread list and the Agents list, showed that a worker carries three names, and that the Inbox reads only two of them:

| Name | Who sets it | Where the Inbox shows it |
| --- | --- | --- |
| The session name of Claude Code (`--name`) | The session that starts the worker | Nowhere |
| The agent label | The owner by hand ("I2C: Chief Of Staff"), else the Inbox by itself (`idea-to-code-2u`, the project and two characters) | The agent column of each thread row |
| The thread name | The owner in the New thread dialog, else the first session that names the thread | The thread column in bold, and the Agents list for a session with no hand-given label |

After the worker had opened its thread as `idea-to-code/wider-research-rule`, the thread column and the Agents list showed that name, and the agent column still showed `idea-to-code-2u`.

The help text of the Inbox (`plannotator inbox --help`) names no way for an agent to set its own agent label. The hand-given labels are kept in `agent-faces.json`, a file of the person, which no check of this run wrote to.

For a session that the Inbox starts itself, the direction is the other way round: the Inbox gives the session the name of the thread (the session of this run is named "Chief Of Staff", like its thread).

## After the check

The worker session was stopped and removed, the card was dropped and the thread was archived.
