# The sizes and models of the sub-agents

Each sub-agent has a size, and each size has a model. A skill that starts a sub-agent names the size and links this file, and never names a model. Read this file before you start a sub-agent.

## The sizes and their default models in Claude Code

| Size | Default model | Roles |
|---|---|---|
| `small` | Haiku | a lookup, a research run |
| `medium` | Sonnet | the code writer, the docs writer, a runnable check, the reader of a library check, the merge writer, the writer of the result-gate guide, the mechanical sub-agent of verify |
| `large` | Opus | the test writer, the code review, the check of a research note, each reader of verify |

A writer of a fix round has the size of its role in the build: the test writer is `large`, and the code writer, the docs writer and the merge writer are `medium`.

## Change a model

A value of `global.models.small`, `global.models.medium` or `global.models.large` in `i2c.yaml` replaces the default model of that size only. The rule of the `CONFIG.md` of the `idea-to-code:setup` skill applies: the workspace file wins for each of them.

A size that `global.models` leaves out runs on the default model of the table above.

## Name the model on the call

In Claude Code the session names the model of the size on each sub-agent call: the value of `global.models` for that size, else the default of the table.

## In agy

In `agy` the sizes hold in Claude Code only, so the session starts each sub-agent with no model named, and the sub-agent runs on the model of the session.
