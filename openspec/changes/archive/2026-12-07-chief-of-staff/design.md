# Design

## Context

The flow runs one piece of work in one session. The owner wants several pieces of work side by side, with one session to talk to and the Plannotator Inbox and Board as the place where each piece of work shows.

Research and nine checks came before this design. The research report is `docs/research/chief-of-staff-router.md`. The checks stand in `evidence/` of this change folder, and the decisions below point at them.

What the checks showed, in short:

- A session can start a named background session of Claude Code from its own shell, with Remote Control on from its start (`evidence/04-start-a-named-worker-session`, `evidence/05-remote-control-in-a-worker-session`).
- A worker session joins an Inbox thread by its name and writes on a Board card of another session. The owner's reply to a worker's message wakes the worker, not the session that opened the thread (`evidence/06-worker-thread-and-card`).
- The Inbox lists a session under the name of its thread, not under its session name (`evidence/06-worker-thread-and-card`).
- A background session cannot write under the main checkout, and can write in the home folder (`evidence/10-background-session-writes`).
- A sub-agent shares the Inbox identity of its parent session, so a sub-agent cannot own a thread (`evidence/01-subagent-inbox-identity`).
- Plannotator ships an experimental Coordinator from version 0.29.20 that starts and watches agent threads from one chat (`evidence/09-plannotator-coordinator`).

## Goals / Non-Goals

**Goals**

- The owner talks to one session, the chief of staff, and each piece of work runs in a session of its own.
- Each worker session is found in the Inbox under a name that the owner set the form of.
- A worker session can run the whole flow, up to each owner gate, without the owner typing each step.
- A background session can write the run folder of its run.

**Non-Goals**

- No parallel work inside a build. The writers of a build stay one at a time.
- No checker of its own. Verify and the result gate stay the check of a run.
- No support for `agy` in the two new skills.
- No use of the Coordinator of Plannotator.
- No wider research rule for explore and propose. That is a run of its own.

## Decisions

### One worker session per piece of work

The chief of staff starts one full session of Claude Code for each piece of work. The owner's replies go to that worker directly, and the chief of staff relays nothing.

Why: one explore alone filled a session past 300,000 tokens, so one session cannot hold several grills. A reply in the Inbox goes to the session that wrote the message it answers, so a worker can own the talk of its thread.

Not chosen: one session that runs every piece of work in sub-agents. A sub-agent cannot ask the owner and shares the Inbox identity of its parent. Also not chosen: no chief of staff at all, with each piece of work started by hand from the Inbox, because the owner wants one place to talk to.

### The chief of staff stands on its own feet

The chief of staff starts workers from its own shell and uses the threads, the Board and the reviews of the Inbox. It names no command of the Coordinator of Plannotator.

Why: the Coordinator was four days old when this was decided, experimental, off by default, and its commands answer only to a chat that the person marked. Every part of the own way ran in a check. The start line of the own way gives the owner's naming and Remote Control, which are unproven under the Coordinator.

Not chosen: a chief of staff that is a coordinator chat, and a skill that uses both ways. The worker skill is written so that a worker which a coordinator starts can load it too, so a later move to the Coordinator keeps the worker skill.

### Claude Code only

The chief of staff skill and the worker skill work in Claude Code. In `agy`, each stops with one line.

Why: background sessions, session names and Remote Control are parts of Claude Code, and every check ran there.

Not chosen: both harnesses from the start, which would need research on three unknowns of `agy` before any design.

The two skills still name each mechanism by its role, and each tool for both harnesses where the text names a tool, as the rule on tool names asks. So the tree check keeps its rule with no exception. This is an assumption of the plan.

### A required switch

`parts.chief_of_staff` is a required key of `i2c.yaml`, `on` or `off`, like every other part.

Why: one rule for all switches. The cost is a breaking release: each repo runs setup once, and setup asks the one key.

Not chosen: a key that may be absent, which would be the first exception to the rule that every switch is required.

### The run folder moves to the home folder

Every run folder stands at `<home>/.i2c/runs/<project>/<name>/`, for every run, with or without the chief of staff. `<project>` is the full path of the main checkout with each `/` turned into `-`. The research folder of work with no run moves to `<home>/.i2c/research/<project>/`.

Why: a worker is a background session and cannot write under the main checkout. One place for every run keeps one rule. The full path as the name of the project keeps two checkouts with one folder name apart; the owner has two such checkouts.

Not chosen: the home folder only for runs of a worker, which gives two places and two rules. Also not chosen: the worktree of the worker, because removing a session can delete its worktree, and no other session finds a folder there.

A step command that finds a run folder only in the old place brings it over: it moves the folder when the session can write the main checkout, and copies it when the session cannot. This is an assumption of the plan, not an answer of the owner.

### The thread name is the name the owner sees

A worker opens its thread as its first act, and names it exactly like its session: `<project>/<run or session>`, where `<project>` is the folder name of the main checkout. When the owner started the thread, the worker joins that thread instead.

Why: the first real start of a worker showed that the Inbox lists a session under its thread name. The worker read its brief first, had no thread for four minutes, and the owner could not find it (`evidence/07-first-worker-start`).

Not chosen: plain words as the thread name, and a short label of the project that would need a new key.

### The start line lives in a script

A script of the plugin builds the start line of a worker session, and the chief of staff runs that script. With a print flag the script starts nothing.

Why: the flag of Remote Control takes an optional value and can take the prompt for its value. One place for the line lets a test run it. A start line with no model takes the default of the machine, so the script names the model and the effort (`evidence/06-worker-thread-and-card`).

Not chosen: the start line as a template in the text of the skill, which a test can only read.

### The chief of staff judges the kind of work

For each request the chief of staff decides whether it is a run of the flow or plain work, and says so in its first line. It answers a question on the state of its workers and a short question itself, and starts a worker for the rest. It edits no file of the repo.

Why: a wrong guess costs the owner one correction, and a question on every request costs one round each time. A worker session held about 48,000 tokens before its first act, so a worker for a one-line question is costly.

Not chosen: the owner names the kind in each request, and a chief of staff that only routes.

### A worker goes on to the next gate

In a worker session, a step command that has ended is followed by the next one with no word of the owner, up to the next owner gate. The gates stay with the owner. In a session that is no worker, each step ends by naming the next command, as today.

Why: the two owner gates already stand where the owner decides. Without this rule a worker waits idle for one word up to four times per run.

Not chosen: the owner starts each step in the thread.

### A worker tells its starter when it stops or ends

A worker sends its starter one session message when its work ends or stops at a gate.

Why: standing outside the Coordinator, nothing else wakes the chief of staff. A session message from one session to another worked in the first real start.

### No record of its own, no agent files, no cap

The chief of staff keeps no file on its workers, apart from the brief and the session file beside it, one pair for each worker. It reads the Board cards, the list of sessions and the `run.yaml` of each run. The change ships two skills and no agent definition file. The chief of staff holds no cap on workers and names the count of live workers at each start.

Why: each of the three records has one writer already, and a fourth copy can go stale. The plugin ships only skills, and `agy` scans the same folder for agent files. A cap is a choice of one person and one machine, and `i2c.yaml` holds only choices of the project.

Not chosen: a register file, agent files started with a flag, and a cap as a key of the config. No cap is an assumption of the plan, not an answer of the owner.

### Four rules taken from the DeepSeek prototype

The chief of staff passes the owner's words on unchanged and marks what it adds. A follow-up goes to the worker that owns the work. The chief of staff never waits for a worker and never polls one. The record of the work, not the session, holds the state.

Why: the owner asked to lean on this source, and these four rules fit a chief of staff that is a plugin of skills. Its daemon, its store and its ticket stages are left out. Which rules to take is an assumption of the plan.

### How a session becomes the chief of staff

The owner starts a session, from the plus of the project in the Inbox or in a terminal, and asks it in words. The session loads the skill. The skill starts no session for itself.

Why: a session that the Inbox starts loads the skills of the plugin from the words of its first message (`evidence/08-inbox-projects-and-agents`). This is an assumption of the plan: the owner was asked and did not answer.

### Names

"Chief of staff" names the part and the session that plays it. "Worker session" names a session that it starts. Both are the owner's words. No glossary entry and no decision record was captured in explore or in propose, and the repo holds no glossary file yet. The capture is put to the owner with the plan.

## Risks / Trade-offs

- **A background session that moves a run folder out of the main checkout would go around the write guard.** So the rule is copy, not move, when the session cannot write there. The old folder then stays until the owner removes it.
- **The start line rests on flags of Claude Code that are not documented for background sessions.** They worked in three checks on version 2.1.337. A new version can change them; the print flag and its test show the line, and the live check shows that it starts.
- **Remote Control puts the transcript of each worker on the servers of Anthropic.** It is the owner's rule for every worker. A project that does not want it has no switch for it in this change.
- **A text test shows that a rule is written, not that a session follows it.** The live check covers one real start.
- **The active change `decision-log-tool` is not archived.** Its delta of `question-ledger` and this one change the same requirement. This delta is written on top of its text.
- **The ledger of this run was written by hand in the old form** and brought into the form of the ledger tool at propose. Its check passes with warnings for the old gaps.

## Slices

### S1: The switch

Delivers: scenarios The switch of the chief of staff is missing, The switch of the chief of staff has a value and Setup mends a file from before the switch. The check script, the example file, the list of keys and the setup skill know `parts.chief_of_staff`.
Seam: the check script run as a command on a repo folder: its exit status and its messages
Depends on: none
Done when: the check script fails on a file with no `parts.chief_of_staff` and names the key, passes on `on` and on `off`, and the example file passes

### S2: The run folder in the home folder

Delivers: scenarios Explore starts a run, Session in a linked worktree, Two checkouts with one folder name, The run folder is outside the checkout, A research run with no run, A run from before the update and Both places hold the run, and the new wording of the requirements of `question-ledger` and `side-steps` that name the place. The lines of `RUN.md` print the new place and bring an old run folder over.
Seam: the lines of `RUN.md` that find the run folder, run in a temporary repo with a temporary home folder
Depends on: none
Done when: the lines print one path under the temporary home folder from a checkout and from its linked worktree, two checkouts with one folder name get two paths, a run folder in the old place is found in the new place after the lines ran, and no skill text names `.i2c/runs/` under the checkout as the place of a run

### S3: The start script

Delivers: scenarios The print flag, The flag of Remote Control does not take the prompt and The name has the wrong form.
Seam: a start script of the plugin, run as a command with a flag that prints the start line and starts nothing
Depends on: none
Done when: the script prints one start line with the name twice, the model, the effort and the path of the brief, refuses a name of the wrong form, and starts no session under the print flag

### S4: The worker skill

Delivers: scenarios A worker starts, The owner answers a worker, Explore ends in a worker, A session that is no worker and A worker reaches the plan gate. The worker skill, and the go-on rule in the four step command skills.
Seam: the skill files, read by the tree check and by text tests, plus one written live check that verify runs by hand
Depends on: S2
Done when: the text tests find each rule of a worker in the worker skill and fail when its sentence is removed, the four step command skills hold the go-on rule behind the worker skill, and the tree check passes

### S5: The chief of staff skill

Delivers: scenarios The switch is off, The owner asks a session to be the chief of staff, A request to change the repo, A loose research, The owner asks where the work stands, The owner asks for a change, The owner's words reach the worker unchanged, A fresh chief of staff session, A third worker starts, The chief of staff skill is loaded in agy and The rest of the plugin in agy. The chief of staff skill, its place in the README and in the reference pages.
Seam: the skill files, read by the tree check and by text tests, plus one written live check that verify runs by hand
Depends on: S1, S3, S4
Done when: the text tests find each rule of the chief of staff in its skill and fail when its sentence is removed, the skill reads the switch before any other act, the tree check passes, and the live check below is written into the tasks of verify

### S6: The way into a worker

Delivers: scenarios The start records the session id, The output holds no id and The owner opens a worker in a terminal. The owner asked for it in words during the build.
Seam: the start script run as a command with a fake `claude` first on PATH that prints an attach line, and the skill file of the chief of staff, read by text tests
Depends on: S3, S5
Done when: the script prints the id and `claude attach <id>`, writes the session file beside the brief, exits other than 0 with no id in the output, and the text tests find the reply rule in the chief of staff skill

The id is the short id that `claude --bg` prints on its `claude attach <id>` line (`evidence/04-start-a-named-worker-session`, `evidence/05-remote-control-in-a-worker-session`). The session file holds one worker, so it is no register: the decision No record of its own still holds. An assumption, checked at the live check: `claude --resume <name>` finds a worker that has ended when it runs in the folder that the worker started in, also after the worker entered a worktree.

## The live check

Verify runs this by hand, once, on a machine with Claude Code and the Plannotator Inbox. It costs one worker session.

1. In a repo with `parts.chief_of_staff: on`, start a session and ask it to be the chief of staff.
2. Ask it for a small plain piece of work that writes a file, so that the chief of staff cannot answer it itself: "As plain work, with no run of the flow: write the names and the sizes of the three largest files of this repo into a new file `largest-files.md` at the root of the repo".
3. Expected: its first line names the kind, plain work. A worker session with a name of the form `<project>/<session>` shows in the list of sessions, with Remote Control on.
4. Expected: an Inbox thread of exactly that name holds the worker's first message, and a Board card of that thread exists, before the worker has answered the request.
5. Expected: when the worker has ended, the chief of staff session holds one session message that names the worker, its thread and its state.
6. Expected: the reply of the chief of staff in the thread names the worker's id, `claude attach <id>` and `claude --resume <name>` with its folder. Run `claude attach <id>` while the worker runs, and `claude --resume <name>` in that folder after it ended: each opens the worker.
7. Stop and remove the worker session, and archive its thread.
