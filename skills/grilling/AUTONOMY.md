# The autonomy of a run

The **autonomy** of a run is how far the session drives the run by itself. Read this file when a step command ends, and when the owner names a value.

## The values

- `step`: the owner starts each step command, so a step command ends by naming the next command and starts no other step command. At `step`, the Idea phase ends by naming `/idea-to-code:build <change>` and starts no build.
- `run`: the session walks the run from the step the owner started to the draft pull request marked ready for review.
- `chief`: the chief of staff starts the runs. It is a default of the project, never the value of one run.
- The value of one run is `step` or `run`.

## Where the value comes from

- The value of a run is, in this order: the value of its log, an `autonomy` event written from the owner's words; else `run`, written as an `autonomy` event when the owner started the run as a new Inbox thread; else `global.autonomy` in the workspace file, the `i2c.yaml` above the main checkout; else `global.autonomy` in the `i2c.yaml` of the repo; else `step`. In both files `chief` reads as `run`.
- Run `context-print autonomy --run <run folder>` before the first answer of each step command. It prints the value and its place (`run`, `workspace`, `repo` or `default`).
- The first answer of each step command names the value and its place.
- When the owner names a value in words, the first answer names the value and the owner's words as its place.
- In a repo whose `i2c.yaml` holds `global.autonomy: chief`, the first answer names `run` and says that it comes from `chief` in `i2c.yaml`.
- A later session of the same run names the value of the log in its first answer, with no word of the owner in that session.
- When the owner names a value in words at the start of a step command, write it with `context-record add event --kind autonomy --value step|run --by owner` before the next act. The first answer of that step names the owner's words as the place of the value.
- When the owner names a new value later, during a run, write the same event before the next act.
- After a change to `step` during a build, the build ends by naming verify.
- When the owner starts a run as a new Inbox thread to a session, write an `autonomy` event with the value `run`, by `agent`.

## At run

- At `run`, when the plan gate has its outcome and the owner did not park the change, the session starts the build by itself, with no word of the owner.
- At `run`, when the build ends, the session starts verify by itself, with no word of the owner, as Verify after a build says.
- At `run`, when the build stops on a design flaw, the session starts the refine of the change by itself, with `/idea-to-code:idea <change>` and no word of the owner. The grill of the refine still asks the owner each question.
- At `run`, when the plan gate of the refine has its outcome and the owner did not park the change, the session resumes the build by itself, with no word of the owner.
- At `step`, when the build stops on a design flaw, the session names `/idea-to-code:idea <change>` and stops: it starts no refine and no build.
- When verify has passed, the session starts Ship by itself, in the same session, with no word of the owner.
- After the final review of Ship has its outcome, Ship pushes the working branch, waits for the checks of the host, archives the change and marks the draft pull request ready for review, with no word of the owner between them.
- The run ends when the draft pull request is marked ready for review.
- The session stops at each owner gate that waits for the owner and at each decision of the owner.

## After the plan gate

- After the plan gate has its outcome, at every value, the session pushes the branch and opens a draft pull request. The exception is the plan gate of a part-built refine, which Push and draft in `PLAN-GATE.md` of the `idea-to-code:owner-gate` skill rules.
- A park is the owner's answer approve and park at the plan gate, or the owner's word to park at `step`.
- A park ends the walk at every value: it starts no build.
- A parked change stays on its pushed branch with its draft pull request.
- A parked change waits for any session to pick it up.

## Verify after a build

- At `run`, a session that built starts the sub-agents of the first pass of verify by itself, one mechanical sub-agent and one reader for each reading check, and runs no check of that pass itself.
- The brief of each sub-agent names the change, the working branch, the pass and its commits, and nothing of the build.
- The session shows the explained file that `findings.py explain` prints to the owner word for word.
- The session changes no word of the file and runs no check of a pass itself.
- A worker starts the sub-agents of verify too, and runs no check of a pass in its own session. In a fix round it runs the red check, the test-file check, the whole suite and the test and check commands, as in every session.
- When verify has not passed (the verdict of [Report and verdict](../verify/SKILL.md)), the session runs a fix round, up to three, and starts new sub-agents for each next pass. A finding still open after the third round goes to the owner, and no fourth round starts before the answers.
- When verify has passed (the verdict of [Report and verdict](../verify/SKILL.md)), verify applies no result gate, and no sub-agent gives a gate its outcome. At `run` the session starts Ship, and at `step` it names `/idea-to-code:ship <change>` and starts no Ship.
- At `step`, the build ends by naming verify for a fresh session of the owner, and the session starts no sub-agent and no verify.

## At chief

- At `chief`, the chief of staff starts one worker session per run, and the run of each worker is at `run`.
- A worker runs the Idea phase up to the plan gate, and after the plan gate it builds, unless the owner parked the change. It goes on through verify to Ship, which stops at the final review for the owner and then marks the draft pull request ready.
- A run that a session other than a worker starts in a repo at `chief` is at `run` too.
- In `agy`, and with Plannotator off, `chief` acts as `run`.

## One run in write work per session

- A session holds at most one run in write work: the write stage, build, verify or Ship.
- A grill writes only the run folder of the run.
- A session holds more grills and threads for reading beside its write work, and writes no file of the repo for them.
- A new run in write work goes to another session, which the session names to the owner, or at `chief` to a new worker.
- A second write stage in a session that holds a run writes no change folder and names the `/idea-to-code:idea` command for another session.
- A session that runs Ship for a change and is asked to build a second change builds nothing for it, and names the build command for another session.

## What stays with the owner

- At every value, a choice of scope, a public contract, a breaking change, a security trade-off or a new dependency stops the run until the owner has answered.
- A writer that hands back such a choice gets one question to the owner, and the session builds no further slice before the answer.
- The session never gives an outcome to an owner gate in place of the owner.
- Nothing but the plan commits is pushed before the result gate has its outcome.
- The session marks no draft pull request ready before the result gate has its outcome.
- At `run`, with the result gate on, the final review of Ship shows the result to the owner, also after a fix round. The session pushes no code of the build and marks no pull request ready for review before the owner's answer.
- The merge of the pull request follows the merge rule of the repo: when the merge rule says that the owner merges, the session merges nothing.
