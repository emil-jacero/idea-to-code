# The sizes and models of the sub-agents

Each sub-agent has a size, and each size has a model. A skill that starts a sub-agent names the size and links this file, and never names a model. Read this file before you start a sub-agent.

## The sizes and their default models in Claude Code

| Type of task | What the sub-agent does | Size | Default model | Roles |
|---|---|---|---|---|
| Gather facts | Reads files or the web and lists what it found. It judges nothing. | `small` | Haiku | a lookup, a research run |
| Run and compare | Runs commands and compares their output with what is expected. It judges no code. | `small` | Haiku | the mechanical sub-agent of verify |
| Write to a plan | Writes what a plan or a brief describes: code, docs, a guide, a check or a draft. | `medium` | Sonnet | the code writer, the docs writer, the merge writer, the drafter of a slice summary, the writer of the result-gate guide, a runnable check, each sub-agent of design-it-twice |
| Design | Decides what correct looks like before the code exists. | `large` | Opus | the test writer |
| Judge | Reads finished work and decides whether it is right. | `large` | Opus | the code review, each reader of verify, the check of a research note, the reader that tidies the debt log. Exception: the reader of a library check runs at `medium`, because it judges facts about a library and not the work of a writer. |

The row Judge runs at `large` because a more capable model judges the work of the model that wrote it.

A writer of a fix round has the size of its role in the build: the test writer is `large`, and the code writer, the docs writer and the merge writer are `medium`.

## Change a model

A value of `global.models.small`, `global.models.medium` or `global.models.large` in `i2c.yaml` replaces the default model of that size only. The rule of the `CONFIG.md` of the `idea-to-code:setup` skill applies: the workspace file wins for each of them.

A size that `global.models` leaves out runs on the default model of the table above.

## Name the model on the call

In Claude Code the session names the model of the size on each sub-agent call: the value of `global.models` for that size, else the default of the table.

## In agy

In `agy` the sizes hold in Claude Code only, so the session starts each sub-agent with no model named, and the sub-agent runs on the model of the session.
