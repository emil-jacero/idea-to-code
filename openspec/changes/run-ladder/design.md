# Design

## Context

A run of the flow is one fixed chain: explore, propose, the plan gate, build, verify, the result gate, then the archive and the pull request. Today the owner starts each link. The merged chief-of-staff change adds one exception: a worker session goes on by itself to the next owner gate, and runs verify in its own session.

What explore found, in short:

- The change agentic-slider planned a setting for how far a session goes by itself, sizes of sub-agents, verify in a fresh sub-agent and a docs pass. Its plan gate was approved, with the owner's wish to wait for the chief of staff. No build started. Its files are in `evidence/07-agentic-slider-plan/`. It was written on top of the unmerged chief-of-staff change, which is now merged and archived: this plan is read against the merged text.
- The owner gate opens the old Review page of Plannotator (`annotate` or `review` with `gate: true`) when `parts.review_tool` is `plannotator`, and shows a summary in the chat otherwise (`skills/owner-gate/SKILL.md`, Show the work).
- The Inbox of Plannotator, its Board and its guided reviews do more than the old page: questions as cards, a verdict on a guided review, one window for every session, and a reply that wakes the session (`evidence/02-plannotator-capabilities/`, `evidence/05-inbox-research/`). The owner's research note on the Inbox is the base of this design.
- Sessions of 5 and 6 December sent Inbox questions written by hand, in three forms, and the Inbox answered with 14 warnings on missing lines (`evidence/01-session-analysis/`, `evidence/04-capture-mechanisms/`). The rules that fixed it live in memory notes of two projects only.
- The ledger tool sends one question to the Inbox (`ask --via inbox`) and reads the answers back (`pull`). No session used the send. `pull` settles a pick that the owner saved and did not send (`skills/ledger/ledger.py`, `answer_args`), because it does not read the state of the question (`evidence/03-interaction-data/`).
- A guided review takes a patch of Markdown files only: the validator of Plannotator 0.29.21 passed a guide on the two Markdown files of an archived change (`evidence/08-guide-on-markdown-diff/`). The owner's comments and verdict on such a guide are not tried yet.
- The reference documents under `docs/reference/` hold 19,159 words, and the tree check fails at 19,166.

## Goals / Non-Goals

**Goals**

- One setting says how far a session drives a run, with a default for the project and a value for one run.
- With Plannotator on, the owner reads and answers every question, gate and report of a run in the Inbox.
- One skill holds every rule of Plannotator, so that one file changes when Plannotator changes.
- A run that the owner does not watch is verified with a clean context, and the owner sees its plan.
- Each sub-agent runs on a model that fits its work, and the docs follow each change.

**Non-Goals**

- No send of a whole question round by the ledger tool. It stays in emil-jacero/idea-to-code#26.
- No records built from the saved threads. The saved file is the raw material for a later change.
- No adversarial reviewer, and no workflow script for the build.
- No model sizes in `agy`.
- No checklist rule for a thread. Plannotator's own guide covers the checklist.

## Decisions

### Three values, one per step of the ladder

`agents.autonomy` is `step`, `run` or `chief`. At `step` the owner starts each step command. At `run` the session walks the run from the step the owner started to the open pull request, and stops at each decision of the owner and each owner gate that is on. At `chief` the chief of staff takes the owner's ideas and starts one worker session per run, and each worker runs at `run`.

Why: the owner described three ways to work, and each value names one. The value `gate` of agentic-slider differed from its `plan` only by a stop after a gate that the owner had just answered, and the answer at a gate is already the word to go on.

Not chosen: the three values of agentic-slider, `step`, `gate` and `plan`.

### A run is at step or at run

The value of one run is `step` or `run`. `chief` is a value of the project only. A run in a repo whose default is `chief` is at `run`, in a worker and in any other session.

Why: `chief` says who starts the runs, not how far one run goes. Each worker runs at `run`, as the owner said.

Not chosen: `chief` as a value of one run. This rule is an assumption of the plan.

### The name is autonomy

The key is `agents.autonomy`, and the docs say "the autonomy of a run".

Why: the reference docs already use "level" for phase, stage and step.

Not chosen: `level` and `handover`.

### Chief replaces the switch of the chief of staff

The switch `parts.chief_of_staff` is removed. The chief of staff skill reads `agents.autonomy` and starts workers only at `chief`. The check script refuses the old key and names `agents.autonomy`. This is a breaking change of `i2c.yaml`, and setup mends an old file.

Why: one key is one choice for the owner. A switch beside the value `chief` gives two keys that can disagree.

Not chosen: a switch that turns the part on, and a value `chief` that needs it.

### Chief acts as run in agy and with Plannotator off

In `agy` the value `chief` acts as `run`, because the chief of staff and the worker are bound to Claude Code. With `parts.plannotator: off` it acts as `run` too, because a worker reaches the owner only through its Inbox thread. The check script reports the pair and passes.

Why: the approved design of agentic-slider and the harness spec allow a part that is bound to one harness. The spec rule "a switch that is off wins" says that a part that is off behaves as in a repo without it, and that the check script reports and does not fail. The case of Plannotator off is an assumption of the plan.

Not chosen: a check script that fails on `chief` with Plannotator off.

### Where the value of a run comes from

The value of a run is, in this order: the owner's words for that run; else `run` for a run that the owner started as a new Inbox thread; else `agents.autonomy` of `i2c.yaml`; else `step`. The run file holds the value of the run and its source, `owner` or `thread`. A value that the run file holds wins over `i2c.yaml`.

Why: `i2c.yaml` holds the choices of the project, and the value of one run is the owner's. The owner's ladder defines its middle step by the owner starting a thread, so that start needs no extra word. The run file is what every later session of the run reads.

Not chosen: the default of `i2c.yaml` and the owner's words only.

### The ledger tool writes and prints the autonomy

The ledger tool gets two commands: `autonomy set` writes the value and its source into the run file, and `autonomy show` prints the value that holds and its place, from the run file, then `agents.autonomy` of the `i2c.yaml` at the root of the checkout, then the default `step`. `autonomy set` accepts `step` and `run`. The run file holds them under one key, `autonomy`, with `value` and `source`, before `events`, so that `events` stays the last key. The names of the two commands and the place of the key are assumptions of the plan.

Why: the ledger tool is the one writer of the run file. A command that prints the value takes the order of the places out of the judgement of a session, and a test can run it.

Not chosen: a session that writes the run file by hand and applies the order from a skill text.

### Each step command names the value and its source

Each of the four step commands runs `autonomy show` before its first answer, and names the value and its source in that answer. When the owner names a value in words, at the start or later, the session runs `autonomy set` before its next act.

Why: the owner sees in every first answer how far the session will go, and can correct it at once.

Not chosen: a flag after the command. A step command reads its input as the text that the person typed.

### One file holds the rule of the autonomy

`skills/grilling/AUTONOMY.md` holds the whole rule: the values, what the session starts at each, what stays with the owner, one run per session, and verify in a sub-agent. Each of the four step commands ends with one line that points at it. The messages of a run stand in the inbox skill. The place of the file, beside `RUN.md` and `LEDGER.md`, is an assumption of the plan.

Why: the skill texts change together, so that no two rules conflict.

Not chosen: a paragraph per value in each step command.

### One run in write work per session

A session holds one run in write work: propose, build or verify. More threads on the same session are for explore and reading only. A new run in write work goes to another session, or at `chief` to a new worker.

Why: one explore filled a session past 300,000 tokens, and a session writes in one worktree at a time (`evidence/06-overlap-with-other-runs/`).

Not chosen: several runs per session with the heavy work in sub-agents, and no rule.

### At run the plan gate always shows the plan

In a run at `run`, a plan gate that is on shows the plan also when none of its criteria holds. Its record names `autonomy` as the source. A plan gate that is off stays off.

Why: at `run` the plan is the last thing the owner sees before the open pull request. A switch that is off wins over every other key.

Not chosen: the criteria alone, under which a plain change could reach GitHub with no review of the owner.

### Run ends at the open pull request

At `run`, after verify has passed and the result gate has its outcome, the session archives the change, pushes and opens the pull request. The merge follows the merge rule of the repo.

Why: nothing is pushed before the result gate has its outcome, and the merge rule stays the owner's.

Not chosen: a stop before the push.

### A worker runs at run

The rule "a worker goes on to the next owner gate" is removed. A worker reads the autonomy of its run like every session, and its run is at `run` unless the owner named another value. The chief of staff passes the owner's words on in the brief, so a value that the owner named reaches the worker. A worker now goes on to the open pull request.

Why: with two rules a worker at `step` would still go on, and `step` would mean two things.

Not chosen: a worker that stops after verify, as the merged skill says.

### Verify in a fresh sub-agent

Wherever a session or a worker starts verify by itself, one fresh sub-agent of the size `large` runs every check of verify and writes the report. Its brief names the change, the working branch and the verify command, and nothing of the build. The session shows the report word for word, runs the fix round, starts a new sub-agent for the second pass, and applies the result gate. At `step` the build names verify for a fresh session, as today. The merged worker skill, which runs verify in its own session, changes.

Why: every read that judges the code then has a clean context, in both harnesses. The result gate cannot move into a sub-agent, because a sub-agent cannot wait for the owner.

Not chosen: verify in the session that built, and a fresh background session for verify.

### Three sizes and one table

Each sub-agent has a size. `skills/grilling/MODELS.md` holds one table: each role with its size, and each size with its default model in Claude Code.

| Size | Model in Claude Code | Roles |
|---|---|---|
| `small` | Haiku | a lookup, a research run |
| `medium` | Sonnet | the code writer, the docs writer, a runnable check, the writer of the result-gate guide |
| `large` | Opus | the test writer, the code review, the sub-agent that runs verify |

Why: the owner named the three models and their kinds of work, and the test writer on the large model. A role that moves is one row. The rows that the owner did not name (a runnable check, the writers of a fix round, the writer of the result-gate guide) are assumptions of the plan.

Not chosen: keys by kind of work, and a key per role.

### An optional agents block

`i2c.yaml` gains a sixth block, `agents`, with `agents.autonomy` and `agents.models.small`, `medium` and `large`. Every key is optional, and an absent key keeps its default. Setup asks the default autonomy and no model.

Why: the `commands` and `rules` blocks work this way already. That setup asks the autonomy and not the models is an assumption of the plan.

Not chosen: required keys.

### The sizes hold in Claude Code only

In `agy` a skill starts each sub-agent with no model, and the table says so in one sentence.

Why: an `agy` sub-agent call takes no model, and agent files would add a second format.

Not chosen: one agent file per size for `agy`.

### The session runs the build

The session starts each writer and each reviewer as a sub-agent with its size, one after the other, as today.

Why: the slices run one at a time, and each stop of a build needs the judgement that the skill text gives to the session.

Not chosen: a workflow script.

### A docs pass after the last slice, and a docs check in verify

After the last code commit, one fresh sub-agent of the size `medium` reads the whole diff and the change folder, and corrects each doc that the change made false or incomplete. Its work is one docs commit before the build report. It changes no code and no test file. The test command and the check command run after it; a failure gets one more docs writer, then goes to the owner. Verify reads each doc that the diff touched or that names a thing the diff changed, and reports a false sentence as a finding under a source of its own.

The reference docs name the docs pass in the stage Report and hand-off of the build, and the docs check in the stage Review of verify, so that the list of stages stays as the docs spec fixes it.

Why: one pass over the whole diff finds what the plan forgot. The run of the two commands after the pass, the one retry and the form of the docs check are assumptions of the plan.

Not chosen: a docs writer in every slice, and the code review alone.

### Plannotator is one switch

`parts.plannotator` is `on` or `off`, and replaces `parts.review_tool`. On: every question, gate and report of a run goes to the Inbox. Off: they go to the chat. The workspace override `workspace.review_tool` becomes `workspace.plannotator`, `on` or `off`, read before the switch of the repo as today. The new key of the workspace block is an assumption of the plan.

Why: the owner wants Plannotator enabled or disabled for the whole flow, and the `parts` block holds one switch per optional part. `review_tool` was its only key that was not a switch.

Not chosen: `review_tool: plannotator | none` kept beside the Inbox, and a workspace block removed.

### The old Review page is removed

No skill opens the Review page of Plannotator (`annotate` or `review` with `gate: true`) any more. An owner who has Plannotator without the Inbox meets the chat. The decision is captured for `docs/decisions.md`.

Why: the owner wants fewer forms in the skills more than a way for that user.

Not chosen: the old page as the fallback when the Inbox is off.

### Setup mends the old keys

In a repo whose `i2c.yaml` holds an old key, setup mends it by a fixed map and lists each change: `parts.review_tool: plannotator` becomes `parts.plannotator: on`, `none` becomes `off`; `parts.chief_of_staff: on` becomes `agents.autonomy: chief`, `off` is removed; `workspace.review_tool` becomes `workspace.plannotator` in the same way. It asks no question for a mapped key. The map is an assumption of the plan.

Why: each old value has one new value with the same meaning.

Not chosen: one question per old key.

### One skill holds Plannotator, and it is named inbox

`skills/inbox/SKILL.md`, the skill `inbox`, holds every rule of Plannotator. Other skills point at it where they ask, gate or report. It repeats only the forms that the flow fixes (the question block, the gate, the card of a run, the hand-over) and names Plannotator's own guide, `plannotator inbox --help`, for the rest. It names the tool of each harness: in Claude Code the Inbox tool of the Plannotator plugin (`plannotator_inbox`), in `agy` the tools of the stdio server `plannotator inbox mcp`. The name of the skill and the forms that it repeats are assumptions of the plan.

Why: one place changes when Plannotator changes, and the skills of the plugin already send an agent to a file of another skill at the point of use.

Not chosen: rules spread over the grilling, owner gate and worker skills, and a copy of Plannotator's whole guide.

### Everything of a run goes to the Inbox

With Plannotator on, every question, gate and report of a run goes to the Inbox, also when the owner types in the chat. With Plannotator on and no Inbox tool in the session, the skill says that Plannotator is missing in this session, and the question or the gate goes to the chat. With Plannotator off, the grilling skill keeps its chat form with lettered options.

Setup is no run and has no thread of `<project>/<run>`, so its questions stay in the chat. This is an assumption of the plan.

Why: the owner wants one place to answer, on any device.

Not chosen: the Inbox only when the owner is away from the chat. A session cannot test whether the owner watches the chat.

### One round in one message

All questions of a round that can be asked now go in one Inbox message. A question that waits on running work is asked in a later message.

Why: the owner answers a round in one reply, and the frontier of the grill already says which questions can be asked now.

Not chosen: one question per message, which the chat form keeps.

### The form of a question block

A question block has plain labels with no letter, one to three sentences of background, a `Pros:` and a `Cons:` line under each choice, a `Recommended: <label>` line and a `Why:` line after the choices, and a `Stakes:` line with each `Stopped:` or `Holds up:` line. No label holds "(recommended)". The chat form is not repeated above the block. The form is an assumption of the plan.

Why: Plannotator's guide asks for plain labels and for these lines, and its send results warned where a session left them out.

Not chosen: the chat form pasted above a bare block.

### One name for thread, run folder and card

The thread of a run is named `<project>/<run>`, where `<project>` is the folder name of the primary checkout. The run folder and the Board card take the same run name. When the owner started the thread, the session names it `<project>/<run>` on its first reply, with `thread` on that reply; when the name does not hold, it renames the thread with `rename_thread`. At the rename at propose, the session renames the thread and the card too, so that the three names stay one. The rename at propose is an assumption of the plan.

Why: the owner finds a run by one name in the Inbox, on the Board and in the home folder. Why naming the owner's thread failed in the run of this change is not checked, so `rename_thread` is the fallback.

Not chosen: names that differ per place.

### Both gates are guided reviews with a verdict

The plan gate is a guided review (`get_guide_brief`, then `submit_guide` with `review: true`) of the git diff that adds the change folder. The result gate is a guided review of the diff of the working branch from its base. The verdict maps to the three answers of the gate: Approve gives `approve`, Approve with line comments gives `approve-with-changes`, Send feedback gives change and show again. The criteria of the gates and the record in `gates.json` stay. The run card goes to In review with a "You:" line while the gate waits.

Why: a guided review is the Inbox form that ends in a verdict, and the owner asked for the review form at the plan gate too. The validator takes a Markdown-only patch (`evidence/08-guide-on-markdown-diff/`).

Not chosen: a message with the files attached and one question at the plan gate.

### Who writes each guide

The session writes the guide of the plan gate. A fresh sub-agent of the size `medium` writes and sends the guide of the result gate. The session keeps the gate and reads the verdict. The split is an assumption of the plan.

Why: a change folder is small and the session wrote it. The diff of a build is large, and one session handed its guide to a sub-agent for that reason (`evidence/02-plannotator-capabilities/`).

Not chosen: a fresh sub-agent for both guides.

### Only the session writes to the owner

A sub-agent reports to the session, and only the session writes to the owner. The one exception is the sub-agent that writes the guide of the result gate. The skills say "the session" for the agent that starts sub-agents and side steps.

Why: one writer per thread keeps the thread readable, and a reply goes back to the session that sent the message.

Not chosen: sub-agents that post their own progress.

### The Board

A run has one Board card, linked to its thread. Each background side step gets its own card, which the session makes when the side step starts and closes when it reports. A side step's card goes to In review with a "You:" line when its finding needs the owner. The run card goes to In review with a "You:" line at each gate. Work that runs in parallel stays read-only: research and runnable checks.

Why: one card is the line of one thread on the Board. A card per side step shows a stuck one by its last-heard time, and each card has one writer.

Not chosen: one card per step, which went stale in the sessions read, and side steps on the run card only.

### The messages of a run

The session writes one short message per closed slice, one when a side step finishes, with its finding and its folder, a hand-over when a step command ends, one when the run waits for the owner, and one when the run ends. With Plannotator on they go to the thread of the run; with it off, to the chat. This replaces the rule of agentic-slider that sent no message for a step or a slice that ended.

Why: the owner wants to be informed as the work moves.

Not chosen: a message only at a stop and at the end.

### The ledger builds the cards, the session sends them

`ask` takes a background, a pro and a con per option, and the stakes of the question, and the ledger keeps them. A new command, `cards`, prints one message body that holds a question block for each open entry not yet sent, built only from the ledger. The session sends that body with its Inbox tool. A new command, `place`, records the message id and the key of each question that the send returned. `pull` then settles the answers. `ask --via inbox` stays as it is, and the skills no longer name it. The names `cards` and `place`, and keeping `ask --via inbox`, are assumptions of the plan.

Why: cards built by the tool have one form that unit tests check, in both harnesses. A send by the tool would lose the wake of the reply in `agy`, and the message keeps its background, attachments and checklist when the session sends it.

Not chosen: cards written by hand, and the tool that builds and sends the whole round.

### Each pull saves the thread

Each `pull` saves the full read of each thread that it read (`read_thread` with `format: full`) as one file in the run folder, under `inbox/<thread id>.json`, and overwrites it at the next pull. No file of it stands in the repo or in the change folder. The path is an assumption of the plan.

Why: the full read holds every reply with its comments, the reactions and the verdicts, and `pull` reads it anyway (`evidence/03-interaction-data/`). A later change can build records from it.

Not chosen: a record of interactions in this change.

### A pick that was not sent settles nothing

`pull` settles a question only when its state in the thread is `sent`. A pick that the owner saved and did not send leaves the entry open. The fake plannotator of the tests returns the state `sent` for an answered question.

Why: the owner may change a saved pick until Send. A settled entry cannot be answered again.

Not chosen: the pick time alone as the sign of an answer.

### The switch comes first, then the inbox skill, then the gates

The first slice is the config keys, the second the inbox skill, and the gates in the Inbox follow as soon as both exist.

Why: the owner gate reads `parts.plannotator`, which the check script must accept first, and it points at the inbox skill for every form. Each slice then leaves the tests green.

Not chosen: the gates in the Inbox as the first slice, which explore assumed before the config keys joined this change.

## Risks / Trade-offs

- **Every repo meets three breaking keys at once.** `parts.review_tool`, `parts.chief_of_staff` and `workspace.review_tool` fail the check script, and every step command stops there. Setup mends them with a fixed map and asks no question for a mapped key.
- **The reference documents are 7 words under their cap.** Each docs task replaces words rather than adds them. The text on the review tool and on the switch of the chief of staff goes, which frees room. A slice whose docs do not fit stops and asks the owner.
- **A text test shows that a rule is written, not that a session follows it.** The live check below covers one real run at `run` with Plannotator on.
- **The owner's comments and verdict on a guided review of Markdown are not tried.** Only the validator is. The live check covers the plan gate in the Inbox.
- **A sub-agent may lack the Inbox tool.** The writer of the result-gate guide needs it. That a sub-agent has the Inbox tool of its session is not checked in either harness. The live check covers it in Claude Code; in `agy` it stays open, and the guide writer then hands its guide and patch to the session, which sends them.
- **A worker now pushes and opens a pull request by itself.** Nothing is pushed before the result gate has its outcome, and the merge rule stays the owner's.
- **A weaker model writes the code.** The tests, the code review and verify stay on the large model, and a project can raise a size in its config.
- **The ledger tool spec of decision-log-tool is not archived.** That change is archived before this one.
- **The evidence of the run holds machine paths and long dashes.** `evidence/05-inbox-research/` copies the help of Plannotator as printed, with paths of one home folder, and the tree check refuses both in a committed file. The session cleans or trims those files when it moves the evidence into the change folder, as the stale copy of the run folder in this worktree shows today.
- **The live check stops at the verdict of the result gate.** A throwaway repo has no remote, so the push and the pull request at `run` are covered by text tests only.

## Slices

### S1: The config keys

Delivers: scenarios A fresh clone, A block that the file does not know, A switch is missing, The switch of Plannotator is missing, An old key of the parts block, Plannotator is no tool name, Another key in the block, An old key of the workspace block, No agents block, The project sets a default autonomy, A value that is no autonomy, One model and no autonomy, An unknown size, Chief with Plannotator off and No word cap in the file. The check script, `CONFIG.md`, `examples/i2c.yaml`, the `i2c.yaml` of this repo and the reference text on the keys.
Seam: the command line of `skills/setup/check_config.py` on fixture files under `maintainer/fixtures/check_config/`
Depends on: none
Done when: the check script passes on the example file and on the repo, fails and names `agents.autonomy` on `parts.chief_of_staff`, `parts.plannotator` on `parts.review_tool` and `workspace.plannotator` on `workspace.review_tool`, names the key on `agents.autonomy: gate` and on `agents.models.huge`, and reports `chief` with `parts.plannotator: off` and passes

### S2: Setup asks and mends

Delivers: scenarios Setup mends a file from before the change, The owner takes the default, A repo from before the block, An old file is mended, An old key in the workspace file, Setup runs a second time and Text after the command.
Seam: the skill text of `skills/setup/SKILL.md`, read by unit tests
Depends on: S1
Done when: the text tests find the question on `parts.plannotator`, the question on `agents.autonomy` with `step` recommended and no question on a model, each line of the map of the old keys and the yes before a change of the workspace file, and the tree check passes

### S3: The inbox skill

Delivers: scenarios A skill that asks the owner, The tool of each harness, The owner types in the chat, Plannotator is off, No Inbox in the session, The workspace wins, A lone clone, A round of three questions, A built question block, Explore starts a thread, The owner started the thread, The name does not hold, The run is renamed at propose, A sub-agent of the build, The run card, A background side step, A finding that needs the owner, A slice closes, A side step finishes, A step ends, The run waits and The run ends.
Seam: the skill text of `skills/inbox/SKILL.md` and of the skills that point at it, read by unit tests, plus the live check at verify
Depends on: S1
Done when: the text tests find each rule of the inbox skill and fail when its sentence is removed, find a line that points at the inbox skill in the grilling, worker and step command skills, and the tree check passes

### S4: The owner gates in the Inbox

Delivers: scenarios The plan gate in the Inbox, The owner approves with line comments, The owner sends feedback, The result gate in the Inbox, The gate in the chat and No skill opens the old Review.
Seam: the skill text of `skills/owner-gate/SKILL.md` and of every file under `skills/`, read by unit tests, plus the live check at verify
Depends on: S3
Done when: the text tests find the guided review of each gate with the writer of its guide, the map of the three verdicts, the "You:" line of the run card and the chat form with Plannotator off, no file under `skills/` holds `annotate`, `gate: true` or `review_tool`, and the tree check passes

### S5: The question round in the ledger tool

Delivers: scenarios A question with its background, An entry from before the fields, A question with no background, The cards of a round, A round with one sent entry, The place of a question, The place of an unknown entry, A pull saves the thread, The saved thread stays out of the repo, A pick saved and not sent and A sent pick.
Seam: the command line of `skills/ledger/ledger.py`, against the fake plannotator and, where installed, the real one with a scratch Inbox
Depends on: S3
Done when: `cards` prints one block per open entry not yet sent, in the form of the inbox skill, `place` records the message id and the key, `pull` writes `inbox/<thread id>.json` in the run folder and leaves an entry with a picked and unsent answer open, and the example lines of the ledger skill run in order

### S6: The autonomy of a run in the ledger tool

Delivers: scenarios No value anywhere, The default of the project, Both places hold a value, A run started as a new Inbox thread, A default of chief, A value that is none of the values and The value is changed.
Seam: the command line of `skills/ledger/ledger.py` on a temporary run folder and a temporary repo
Depends on: S1
Done when: `autonomy show` prints `step`, the default of `i2c.yaml` or the value of the run file with its place, in that order of winning, prints `run` for a default of `chief`, and `autonomy set` refuses a value other than `step` and `run` and leaves the run file as it was

### S7: The rule of the autonomy

Delivers: scenarios Explore ends at step, Explore ends at run, The plan gate ends at run, Verify passes at run, A run in a repo at chief, The owner names a value at the start, A later session of the same run, The owner changes the value in a run, An explore beside a build, A second run in write work, A writer hands back a new dependency at run, A criterion of the result gate holds at run, The merge rule says that the owner merges, A plain change at run, The same change at step and The plan gate is off at run.
Seam: the skill text of `skills/grilling/AUTONOMY.md`, the four step command skills and the owner gate skill, read by unit tests, plus the live check at verify
Depends on: S3, S4, S6
Done when: the text tests find each rule of the autonomy in `AUTONOMY.md` and fail when its sentence is removed, each step command skill holds one line that names that file and no other sentence that names a value, the owner gate holds the rule of the plan gate at `run`, and the tree check passes

### S8: The chief of staff and the worker

Delivers: scenarios The autonomy is not chief, Plannotator is off for the chief, Explore ends in a worker, A worker after the plan gate, The owner names step to the chief of staff, The chief of staff skill is loaded in agy and The rest of the plugin in agy.
Seam: the skill text of `skills/chief-of-staff/SKILL.md` and `skills/worker/SKILL.md`, read by unit tests, plus the live check at verify
Depends on: S7
Done when: the text tests find `agents.autonomy` read first in the chief of staff skill and no `parts.chief_of_staff` under `skills/`, find in the worker skill one line that names `AUTONOMY.md` and no go-on rule of its own, and the tree check passes

### S9: Verify in a fresh sub-agent

Delivers: scenarios The build ends at run, A worker starts verify, Verify in a session that did not build, Verify finds a fault, Verify passes and The build ends at step.
Seam: the skill text of `skills/grilling/AUTONOMY.md`, `skills/verify/SKILL.md`, `skills/slice-build/SKILL.md` and `skills/worker/SKILL.md`, read by unit tests and the tree check
Depends on: S8
Done when: the text tests find the brief of the sub-agent that runs verify and the rule that the session changes no word of its report, no skill runs verify in the session that built, the tree check holds the sentence of the build for `step` and the one for a session that goes on by itself, and `README.md` and `docs/reference/verify.md` say how verify keeps a clean context at each value

### S10: Sizes and models

Delivers: scenarios The writers of a slice, A research run, The writer of the result-gate guide, A size in each skill that starts a sub-agent, No model in the config, The project changes one size, A build in agy and No model for a size.
Seam: the skill text of `skills/grilling/MODELS.md` and of each skill that starts a sub-agent, read by unit tests, plus the live check at verify
Depends on: S1, S4, S9
Done when: the text tests find the three sizes with their models in `MODELS.md`, a size and no model in each skill text that starts a sub-agent, and the sentence on `agy`, and the tree check passes

### S11: The docs pass

Delivers: scenarios A change that alters documented behaviour, No doc is touched by the change, A doc that the plan forgot, A docs test fails after the docs pass, The failure stays, A doc still names a removed flag and The docs are true.
Seam: the skill text of `skills/slice-build/SKILL.md`, `skills/slice-build/BRIEFS.md` and `skills/verify/SKILL.md`, read by unit tests, plus the live check at verify
Depends on: S9, S10
Done when: the text tests find the brief of the docs writer, the docs commit before the build report and the docs check of verify, `docs/reference/build.md` and `docs/reference/verify.md` name the docs pass and the docs check with no new stage, the tree check passes, and the live check below is written into the tasks of verify

## The live check

Verify runs this by hand, once, on a machine with Claude Code and Plannotator with the Inbox and the Board on. It costs one small run.

1. Make a throwaway repo that is set up for the flow, with both gates on, `parts.plannotator: on`, a test command, a one-file program and a README that describes it. Install the plugin from the working branch.
2. Start a session there. In the Inbox, start a new thread to that session that asks for a toy change: a new flag of the program that makes one sentence of the README false.
3. Expected: the first reply names `run` and a new Inbox thread as its source, and names the thread `<project>/<run>`. The Board holds one card of that name, linked to the thread.
4. Expected: the questions of explore come in one message, each block with no letter, a `Why:` line and `Pros:` and `Cons:` lines. Answer them in the Inbox. The ledger settles them after `pull`, and the run folder holds the saved thread.
5. Expected: the plan gate is a guided review of the change folder with a verdict, and the run card is in In review with a "You:" line. Approve it with one line comment.
6. Expected: the build starts with no further word. The test writer runs on the model of the size `large`, and the code writer on the model of the size `medium`. The thread gets one short message per closed slice.
7. Expected: after the last code commit, the branch holds one docs commit that corrects the README, before the commit of the build report.
8. Expected: the session starts one sub-agent for verify, and shows its report, which lists the docs check. A fresh sub-agent sends the guided review of the result gate.
9. The check ends at the verdict of the result gate: the repo has no remote, so no push and no pull request follow. Remove the repo, its run folder, its thread and its card.
