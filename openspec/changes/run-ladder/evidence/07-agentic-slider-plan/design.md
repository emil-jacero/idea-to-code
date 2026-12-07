# Design

## Context

A run of the flow is one fixed chain: explore, propose, the plan gate, build, verify, the result gate, then the archive and the pull request. Today the owner starts each link: every step command ends by naming the next command. The owner wants to set how much of that chain a session moves through by itself.

What explore found, in short:

- The build already gives each test and each line of code to a fresh sub-agent, and the session only orchestrates (`skills/slice-build/SKILL.md`). No skill names a model for a sub-agent.
- In Claude Code the caller names a model on each sub-agent call. In `agy` a call takes no model: only an agent definition file names one.
- A written rule keeps verify out of the session that built, so that verify reads the work without the context that wrote it. The README lists it as a feature, and the tree check locks its sentence.
- A sub-agent starts with a clean context and can start sub-agents of its own, in both harnesses. It cannot wait for the owner.
- The chief-of-staff change, approved and in its build, holds the rule that a worker session goes on to the next owner gate. It says nothing on the rule of verify.
- `docs/reference/README.md` defines "the three levels of the flow": phase, stage and step. So the new setting is not called a level.
- The run `plannotator-usage`, in its explore, settles how every session uses the Plannotator Inbox, the Board and the reviews.

No side step ran: every fact above comes from the repo, from the change folder of the chief of staff and from the research notes of that run.

## Goals / Non-Goals

**Goals**

- One setting says who starts the next step of a run, with a default for the project and a value for one run.
- A run that the owner does not watch is verified with a clean context, and the owner sees its plan.
- Each sub-agent runs on a model that fits its work.
- The docs of a repo follow a change without a task for each doc.

**Non-Goals**

- No adversarial reviewer. The owner wants research first, and a form with several agents that argue or form a quorum.
- No workflow script for the build. The session runs it, as today.
- No model sizes in `agy`.
- No rule on how a session uses the Inbox, the Board or the reviews. The run `plannotator-usage` owns that.
- No change to the owner gates other than one: when the plan gate shows the plan.

## Decisions

### Three named values, apart from the gates

The setting is the autonomy of a run, with the values `step`, `gate` and `plan`. It says who starts the next step. The two owner gates keep saying where the owner reviews.

Why: the chain of a run is fixed, so "how agentic" comes down to the points where the session stops for the owner. Three names cover the two ends that the owner described and the rule that the chief of staff has today.

Not chosen: a number, which says nothing by itself, and one switch per link of the chain, which gives sixteen combinations that mostly make no sense.

### The name is autonomy

The key is `agents.autonomy`, and the docs say "the autonomy of a run".

Why: the reference docs already use "level" for phase, stage and step. A second meaning in the same docs would be a fuzzy term.

Not chosen: `level`, which the owner used first, and `handover`.

### A default for the project and a value for one run

`i2c.yaml` holds the default of the project. The run file of a run holds the value of that run, and it wins. With neither, the value is `step`.

Why: a spec rule says that `i2c.yaml` holds the choices of the project and no choice of one person. The default is a choice of the project. The value of one run is the owner's, and the run file is what every later session of a run reads.

Not chosen: the run file only, which gives a worker no default, and `i2c.yaml` only, which makes the owner edit a committed file to walk one run by hand.

### The ledger tool sets and prints the autonomy

The ledger tool gets two commands: one writes the autonomy of a run into its run file, one prints the value that holds and the place it came from. The print command reads the run file first, then `agents.autonomy` of the `i2c.yaml` at the root of the checkout it runs in.

Why: the ledger tool is the one writer of the run file. A command that prints the value takes the order of the two places out of the judgement of a session, and a test can run it.

Not chosen: a session that writes the run file by hand and applies the order from a skill text.

The run file holds the value under one key, `autonomy`, which stands before `events`, so that `events` stays the last key. This is an assumption of the plan.

### The owner sets the value in words

The owner names the value in words, at the start of a step command or later. The session writes it with the ledger tool, and each step command names the value that holds in its first answer.

Why: a step command reads its input as the text that the person typed, with no flag and no placeholder. The owner gate already takes the owner's word for one change.

Not chosen: a flag after the command.

### One file holds the rule

`skills/grilling/AUTONOMY.md` holds the whole rule: the three values, what the session starts at each, what stays with the owner, verify in a sub-agent, and when the session writes to the owner. Each of the four step commands ends with one line that points at it. No step command holds a sentence of its own on a value.

Why: the owner asked that the skill texts change together so that no two rules conflict. `RUN.md` and `LEDGER.md` of the same skill hold the run folder and the ledger in the same way.

Not chosen: a paragraph per value in each step command. The place of the file, beside `RUN.md`, is an assumption of the plan.

### A worker follows the autonomy of its run

The rule of the chief-of-staff change, "a worker goes on to the next owner gate", is removed. A worker reads the autonomy of its run like every session. The chief of staff passes the owner's words on, so a value that the owner named reaches the worker. The sentence that the chief-of-staff change adds to the four step commands is replaced by the line that points at `AUTONOMY.md`.

Why: with two rules, a worker at `step` would still go on, and `step` would mean two things.

Not chosen: a worker that is never below `gate`. A repo that wants that sets its default to `gate`.

### At plan, the plan gate always shows the plan

In a run at `plan`, a plan gate that is on shows the plan also when none of its criteria holds. Its record names `autonomy` as the source of the outcome. A plan gate that is off stays off.

Why: at `plan`, the plan is the last thing the owner sees before the open pull request. A switch that is off wins over every other key, so `gates.plan: off` still means no review.

Not chosen: the criteria alone, under which a plain change could reach GitHub with no review of the owner at all.

### Plan ends at the open pull request

At `plan`, after verify has passed and the result gate has its outcome, the session archives the change, pushes and opens the pull request.

Why: two rules already guard this and stay: nothing is pushed before the result gate has its outcome, and the merge follows the merge rule of the repo.

Not chosen: a stop before the push, which keeps a wait that the value exists to remove.

### Verify in a fresh sub-agent

When the session that built starts verify by itself, one fresh sub-agent of the size `large` runs every check of verify and writes the report. Its brief names the change, the working branch and the verify command, and nothing of the build. The session shows the report word for word, runs the fix round as it ran the build, starts a new sub-agent for the second pass, and applies the result gate. At `step` nothing changes: the build names verify for a fresh session.

Why: every read that judges the code then has a clean context, in both harnesses. The result gate cannot move into a sub-agent, because a sub-agent cannot wait for the owner.

Not chosen: a fresh background session for verify, which works in Claude Code only and needs the start script of the chief of staff. Also not chosen: verify in the session that built, which gives up the rule exactly when the owner watches least.

The cost: the session that built applies the result gate. It judges the criteria of the gate from files, not from its memory of the build.

### The session writes at a stop and at the end

At `gate` and `plan` the session writes to the owner when the run waits for the owner and when it ends or stops. It sends no message for a step or a slice that ended. With the Inbox in the session, the messages go into the thread of the run, and the checklist and the Board card show the progress in between. With no Inbox they are chat messages.

Why: a message is for something that needs the owner, and a checklist and a card notify no one.

Not chosen: a message per step or per slice. The form of an Inbox message, a card and a gate in the Inbox is left to the run `plannotator-usage`. That the reports fall back to the chat is an assumption of the plan.

### Three sizes and one table

Each sub-agent has a size. `skills/grilling/MODELS.md` holds one table: each role with its size, and each size with its model in Claude Code.

| Size | Model in Claude Code | Roles |
|---|---|---|
| `small` | Haiku | a lookup, a research run |
| `medium` | Sonnet | the code writer, the docs writer, a runnable check |
| `large` | Opus | the test writer, the code review, the sub-agent that runs verify |

Why: the owner named the three models and their kinds of work. The test writer is on the large model, in the owner's words "because it will write tests that are RED for the right reason better". Keys by size stay three whatever the roles do later: a role that moves is one row of the table.

Not chosen: keys by kind of work, where the key of the reviewers would also set a writer, and a key per role. The rows that the owner did not name (a runnable check, the writers of a fix round) are an assumption of the plan.

### An optional block in the config

`i2c.yaml` gains a sixth block, `agents`, with `agents.autonomy` and `agents.models.small`, `medium` and `large`. Every key is optional, and an absent key keeps its default. Setup asks the default autonomy and no model.

Why: the `commands` and `rules` blocks work this way already. The chief-of-staff change makes each repo run setup once for its required switch, and a second breaking key right after it costs every repo twice.

Not chosen: required keys, and a model table that no project can change. That setup asks the autonomy and not the models is an assumption of the plan.

### The sizes hold in Claude Code only

In `agy` a skill starts each sub-agent with no model, and the table says so in one sentence.

Why: an `agy` sub-agent call takes no model. Agent files would add a second format to keep in step, and the research names a fault where a tool name that `agy` cannot map makes a sub-agent hang. The chief-of-staff change already allows a part that is bound to one harness and says so.

Not chosen: one agent file per size for `agy`.

### The session runs the build

The session starts each writer and each reviewer as a sub-agent with its size, one after the other, as today.

Why: a written rule runs the slices one at a time, so a script gains no parallel work. Each stop of a build, for a question or a failed check, needs judgement that the skill text gives to the session.

Not chosen: a workflow script, which would be two scripts for the two harnesses and a second way to build.

### A docs pass after the last slice

After the last code commit, one fresh sub-agent of the size `medium` reads the whole diff and the change folder, and corrects each doc that the change made false or incomplete. Its work is one docs commit before the build report. It changes no code and no test file. The test command and the check command run after it; a failure gets one more docs writer, and then goes to the owner.

Why: docs describe the whole change, so one pass over the whole diff finds what the plan forgot, with one sub-agent per build.

Not chosen: a docs writer in every slice, and docs only as tasks of a slice. The run of the two commands after the pass, and the one retry, are an assumption of the plan.

### Verify checks the docs

Verify reads each doc that the diff touched and each doc that names a thing that the diff changed. A sentence that the change made false is a finding. The check is one of the fixed checks of verify, so it runs with or without a verify rules file.

Why: the owner asked that the docs are verified. The code review checks written standards, not whether a doc is true, and it reads only the diff.

Not chosen: the code review alone. The form of the check is an assumption of the plan: the owner asked for the check and did not choose its form.

### Names, and no decision record

"Autonomy" names the setting, "size" names the model class of a sub-agent, and "docs pass" names the pass of the docs writer. They are defined in `AUTONOMY.md`, `MODELS.md` and the reference docs. The owner asked for a glossary: propose wrote `GLOSSARY.md` at the root of the repo, the first glossary file of the repo, with these three terms. No decision record is offered: each decision here is a rule of how the flow behaves, and such a rule goes into a spec.

## Risks / Trade-offs

- **This change stands on a change that is not on the default branch.** It replaces a requirement of the chief of staff and edits files that it adds. The build starts after that change is merged and archived. If the chief-of-staff change is altered before its merge, the tasks of slice 4 are read again against its final text.
- **Two changes edit the owner gate skill.** This one adds one rule, the run `plannotator-usage` moves the gates into the Inbox. The second to be built starts from the text of the first.
- **A text test shows that a rule is written, not that a session follows it.** The live check below covers one real run at `plan`.
- **The live check stops at a passed verify.** A throwaway repo has no GitHub remote, so the push and the pull request at `plan` are covered by text tests only.
- **The docs pass can break a test late**, in a repo that tests its docs. The pass may change no test file, so such a failure can end at the owner.
- **A weaker model writes the code.** The code writer and the docs writer move from the model of the session to the medium model. The tests, the code review and verify stay on the large model, and a project can raise a size in its config.
- **The ledger of this run holds one correction made outside the ledger tool.** Three of its texts named the home folder in the form of one machine, which the check command of the repo refuses in a committed file: one claim, and one option and one predicted outcome of the first choice of explore. The owner allowed the correction: each now says `<home>/`, and the hash file was written again. No meaning changed.
- **`workflow.html` keeps showing a run at `step`.** The requirement that the page may simplify the reference allows it. This is an assumption of the plan.

## Slices

### S1: The agents block

Delivers: scenarios A fresh clone, A block that the file does not know, No agents block, The project sets a default autonomy, A value that is no autonomy, One model and no autonomy, An unknown size and A repo from before the block. The check script, the example file and the list of keys know the `agents` block.
Seam: the check script, run as a command on a repo folder: its exit status and its messages
Depends on: none
Done when: the check script passes on a file with no `agents` block and on the example file, fails on `agents.autonomy: fast` and on `agents.models.huge` with the name of the key, and fails on a seventh top-level key

### S2: The autonomy of a run in the ledger tool

Delivers: scenarios No value anywhere, The default of the project, Both places hold a value, A value that is none of the three and The value is changed.
Seam: the ledger tool, run as a command on a temporary run folder and a temporary repo
Depends on: S1
Done when: the print command prints `step`, the default of `i2c.yaml` or the value of the run file with its place, in that order of winning, and the write command refuses a fourth value and leaves the run file as it was

### S3: The rule of the autonomy

Delivers: scenarios Explore ends at step, Explore ends at gate, Verify passes at gate, The plan gate ends at plan, Verify passes at plan, The owner names a value at the start, A later session of the same run, The owner changes the value in a run, A writer hands back a new dependency at plan, A criterion of the result gate holds at plan, The merge rule says that the owner merges, A run with no stop at plan, Progress with no message, A session with no Inbox and The owner takes the default. `AUTONOMY.md`, the line that points at it in each of the four step commands, and the question of setup.
Seam: the skill files and the docs, read by the tree check and by text tests, plus one written live check that verify runs by hand
Depends on: S2
Done when: the text tests find each rule of the autonomy in `AUTONOMY.md` and fail when its sentence is removed, each of the four step command skills holds one line that names that file and no other sentence that names a value, and the tree check passes

### S4: The plan gate and the worker

Delivers: scenarios A plain change at plan, The same change at gate, The plan gate is off, Explore ends in a worker at gate, Explore ends in a worker at step and The owner names plan to the chief of staff. The rule of the plan gate at `plan` in the owner gate skill, and the worker skill and the chief of staff skill without a go-on rule of their own.
Seam: the skill files and the docs, read by the tree check and by text tests, plus one written live check that verify runs by hand
Depends on: S3
Done when: the text tests find the rule of the plan gate at `plan` in the owner gate skill, find no go-on rule in the worker skill apart from the line that names `AUTONOMY.md`, and the tree check passes

### S5: Verify in a fresh sub-agent

Delivers: scenarios The build ends at gate, Verify in a session that did not build, Verify finds a fault, Verify passes and The build ends at step.
Seam: the skill files and the docs, read by the tree check and by text tests, plus one written live check that verify runs by hand
Depends on: S3
Done when: the text tests find the brief of the sub-agent that runs verify and the rule that the session changes no word of its report, the tree check holds the sentence of the build for `step` and the one for a session that goes on by itself, and the README and `docs/reference/verify.md` say how verify keeps a clean context at each value

### S6: Sizes and models

Delivers: scenarios The writers of a slice, A research run, A size in each skill that starts a sub-agent, No model in the config, The project changes one size, A build in agy and No model for a size.
Seam: the skill files and the docs, read by the tree check and by text tests, plus one written live check that verify runs by hand
Depends on: S1, S5
Done when: the text tests find the three sizes with their models in `MODELS.md`, find a size and no model in each skill text that starts a sub-agent, and find the sentence on `agy`, and the tree check passes

### S7: The docs pass

Delivers: scenarios A change that alters documented behaviour, No doc is touched by the change, A doc that the plan forgot, A docs test fails after the docs pass, The failure stays, A doc still names a removed flag and The docs are true.
Seam: the skill files and the docs, read by the tree check and by text tests, plus one written live check that verify runs by hand
Depends on: S5, S6
Done when: the text tests find the brief of the docs writer, the docs commit before the build report and the docs check of verify, `docs/reference/build.md` and `docs/reference/verify.md` name the docs pass and the docs check, the tree check passes, and the live check below is written into the tasks of verify

## The live check

Verify runs this by hand, once, on a machine with Claude Code. It costs one small run.

1. Make a throwaway repo that is set up for the flow, with both gates on, a test command, a one-file program and a README that describes it. Install the plugin from the working branch.
2. Start a session there and ask for a toy change in words, with propose, "at plan autonomy": a new flag of the program that makes one sentence of the README false.
3. Expected: the first answer names `plan` and the run file as its place.
4. Expected: the plan gate shows the plan and waits. Approve it.
5. Expected: the build starts with no further word. The test writer runs on the model of the size `large`, and the code writer on the model of the size `medium`.
6. Expected: after the last code commit, the branch holds one docs commit that corrects the README, before the commit of the build report.
7. Expected: the session starts one sub-agent for verify, and shows its report, which lists the docs check.
8. Expected: between the approval of the plan and the end of verify, the owner got no message, and the run file holds the events of build and verify.
9. The check ends at the passed verify: the repo has no remote, so no push and no pull request follow. Remove the repo.
