# The first real worker start, done by hand

Date: 2026-12-06. Claude Code 2.1.337.

## The question

Does the start of a worker session, as the wiring of this run describes it, hold on real work? The owner approved the start. The work is the explore step of a second run, `wider-research-rule`.

## What was run

The session of this run played the front desk. It wrote the brief in `brief.md` beside this file, and ran one command from its shell:

```sh
env -C <main checkout> claude --bg --name idea-to-code/wider-research-rule --remote-control idea-to-code/wider-research-rule --model fable --effort high "Read the file <path of brief.md> in full and do what it says. ..."
```

The answer was `backgrounded · 8c8479cd · idea-to-code/wider-research-rule`.

## What the start showed

| Point | Result |
| --- | --- |
| A start in the main checkout from a session that sits in a worktree | Works with `env -C <folder>`. With no `env -C`, the worker takes the folder of the starting shell, as the check 06 showed. |
| The name | `claude agents --json` lists the session under `idea-to-code/wider-research-rule`. |
| The model | Named in the start line with `--model` and `--effort`. The check 06 showed that a start line with no model takes the default of the machine. |
| The worktree | Within about a minute the session's working folder was `.claude/worktrees/wider-research-rule`: it entered its own worktree, as the brief told it. |
| The brief as a file | The prompt holds one sentence and the path of the brief. The brief stays in this folder as the record of what the worker was told. |

## What the brief had to carry

These are facts that no skill of the flow tells a worker today. Each one is a candidate for the text of the front desk:

1. The owner is not in the worker's chat, and every question goes to a thread with a given name.
2. The line of the Inbox tool "If another agent started you, report to it instead" has to be set aside, because the owner wants each worker to talk to them directly.
3. A background session cannot write the shared checkout: enter a worktree first, and keep the run folder there.
4. The shell of a worktree session refuses chained commands.
5. `i2c.yaml` and the repo guide may stand uncommitted in the main checkout, where a worktree does not see them.
6. What the worker must not design, because another run owns it.

## The first fault: the owner could not find the worker

Four minutes after the start, the owner reported that the Agents list of the Inbox showed the worker as "idea-to-code", and that they could not tell which thread it was on. The worker was still reading its brief and the skills, and had opened no thread. The Inbox lists a session by the name of its thread, not by its session name (see `../06-worker-thread-and-card/README.md`).

What was done: the starting session sent the worker one session message that told it to open its thread at once, and to name the thread like the session, `idea-to-code/wider-research-rule`.

What it means for the design:

1. The first act of a worker is to open its thread and its card, before it reads anything else.
2. The name of the thread is what the owner sees. The session name alone does not carry the owner's naming scheme into the Inbox.

## Not shown yet

- Whether the worker opens its thread and its card as told, and whether its questions keep the form.
- Whether the owner's replies reach it.
- How the front desk learns that the worker has ended or stopped.

This file is extended when the worker has reported in its thread.
