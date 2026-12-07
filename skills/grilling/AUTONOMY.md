# The autonomy of a run

The **autonomy** of a run is how far the session drives the run by itself. Read this file when a step command ends, and when the owner names a value.

## The values

- `step`: the owner starts each step command, so a step command ends by naming the next command and starts no other step command.
- `run`: the session walks the run from the step the owner started to the open pull request.
- `chief`: the chief of staff starts the runs. It is a default of the project, never the value of one run.
- The value of one run is `step` or `run`.

## Where the value comes from

- The value of a run is, in this order: the value of its run file, written from the owner's words; else `run`, written into the run file when the owner started the run as a new Inbox thread; else `agents.autonomy` in `i2c.yaml`, with `chief` read as `run`; else `step`.
- Run `ledger.py autonomy show` before the first answer of each step command.
- The first answer of each step command names the value and its place.
- When the owner names a value in words, the first answer names the value and the owner's words as its place.
- In a repo whose `i2c.yaml` holds `agents.autonomy: chief`, the first answer names `run` and says that it comes from `chief` in `i2c.yaml`.
- A later session of the same run names the value of the run file in its first answer, with no word of the owner in that session.
- When the owner names a value in words at the start of a step command, write it with `ledger.py autonomy set`, the source `owner` and the owner's words, before the next act.
- When the owner names a new value later, during a run, write it with `ledger.py autonomy set` before the next act.
- After a change to `step` during a build, the build ends by naming verify.
- When the owner starts a run as a new Inbox thread to a session, write `run` with `ledger.py autonomy set` and the source `thread`.

## At run

- At `run`, when explore ends, the session starts propose by itself, with no word of the owner.
- At `run`, when the plan gate has its outcome, the session starts the build by itself, with no word of the owner.
- At `run`, when the build ends, the session starts verify by itself, with no word of the owner, as Verify after a build says.
- When verify has passed and the result gate has its outcome, the session archives the change, pushes the working branch and opens the pull request, with no word of the owner between them.
- The run ends at the open pull request.
- The session stops at each owner gate that waits for the owner and at each decision of the owner.

## Verify after a build

- At `run`, a session that built starts one fresh sub-agent by itself, and the sub-agent runs the checks of verify and writes the report.
- The brief of the fresh sub-agent names the change, the working branch and the verify command, and nothing of the build.
- The session shows the report of the sub-agent word for word.
- The session changes no word of the report and runs no check itself.
- A worker starts the fresh sub-agent for verify too, and runs no check of verify in its own session.
- When the report holds a finding, the session runs the fix round, and starts a new fresh sub-agent for the second pass.
- When the report holds no finding, the session applies the result gate itself, and no sub-agent applies it.
- At `step`, the build ends by naming verify for a fresh session of the owner, and the session starts no sub-agent and no verify.

## At chief

- At `chief`, the chief of staff starts one worker session per run, and the run of each worker is at `run`.
- A run that a session other than a worker starts in a repo at `chief` is at `run` too.
- In `agy`, and with Plannotator off, `chief` acts as `run`.

## One run in write work per session

- A session holds at most one run in write work: propose, build or verify.
- A session takes more threads for explore and for reading, and writes no file of the repo for them.
- A new run in write work goes to another session, which the session names to the owner, or at `chief` to a new worker.
- A second propose in a session that holds a run writes no change folder and names the propose command for another session.

## What stays with the owner

- At every value, a choice of scope, a public contract, a breaking change, a security trade-off or a new dependency stops the run until the owner has answered.
- A writer that hands back such a choice gets one question to the owner, and the session builds no further slice before the answer.
- The session never gives an outcome to an owner gate in place of the owner.
- Nothing is pushed before the result gate has its outcome.
- After a fix round at `run`, the result gate shows the result to the owner, and nothing is pushed before the owner's answer.
- The merge of the pull request follows the merge rule of the repo: when the merge rule says that the owner merges, the session merges nothing.
