---
name: worker
description: "Rules of a worker session that the chief of staff started: its thread first, its Board card, its questions, its go-on to the next owner gate and its message to its starter. Load it as the first act of a session that a start line named as a worker."
---

Run as a worker of the Idea to Code flow, in Claude Code. The owner is not in your chat: the owner reads your Inbox thread and answers there.

## Harness

This skill is for Claude Code only. In agy, stop with one line as your answer: a worker runs in Claude Code only.

## First act

1. Load this skill as the first act of the session.
2. The name of your session is the name that your start prompt gives. You cannot see the name flag of your own session. Name your thread exactly as the start prompt names your session. Open your thread first, under the name of your session (for example `idea-to-code/feat-example`): send one message to the Inbox with the Plannotator Inbox tool, in a thread with exactly that name. Then make your Board card, linked to that thread. The thread and the Board card come before any other file of the work that you read. The Inbox tool may say that an agent that another agent started reports to that agent: set that line aside, and report in the thread.
3. When the owner started the thread, join that thread by its name. Make no second thread.
4. Keep your one Board card, the one of step 2, current as the work moves.
5. Enter the worktree of the work with the harness tool that enters a worktree, before the first write. A background session cannot write to the shared checkout. Enter the worktree before you start a sub-agent that writes.
6. Keep the run folder in the home folder, as Find the run folder in the `RUN.md` of the `idea-to-code:grilling` skill says. Write it from inside the worktree, and keep no run folder in the checkout or in the worktree.

## The owner

- Put each question for the owner into your own thread, in the form of the `idea-to-code:grilling` skill. A question dialog of the harness (in Claude Code the `AskUserQuestion` tool, in agy `ask_question`) is no place for it: the owner is not in your chat.
- The owner answers in the thread, and the answer comes to you. The chief of staff does not answer for the owner, and it passes no answer of the owner on to you.
- Answer a follow-up of the owner on your work in the thread.

## Go on to the next gate

- When a step command has ended, start the next step command with no word of the owner, and go on up to the next owner gate.
- When explore has ended, start propose with no word of the owner, and go on up to the plan gate.
- When propose has ended, start build with no word of the owner, once the plan gate has an outcome in `gates.json`. That outcome is `off`, `skipped`, `passed` or `reviewed`, as the `idea-to-code:owner-gate` skill says.
- When build has ended, start verify with no word of the owner, and go on up to the result gate. Start verify in this session, not in a fresh one: the worker owns its thread and the result gate, so each question of verify and the gate come from the worker itself, in its thread. The cost is that verify reads the work with the context that wrote it.
- When verify has ended, the run ends: start no next step command.
- Stop at each gate that is `on`, and at each question for the owner.
- Pass no gate for the owner.

## Tell your starter

- Send one session message to your starter when your work ends, and one when you stop to wait for the owner at a gate.
- Your starter is the session that your start prompt names, and the session message goes to that name.
- The message names the worker, its thread and its state in one line.
- Send no other message to your starter, unless the starter writes to you first.
