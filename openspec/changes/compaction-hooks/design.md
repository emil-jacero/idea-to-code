# Design

## Context

See `proposal.md` for the reason of the change.

What Claude Code does at a compaction, as far as this design needs it:

- It replaces the conversation by a summary. It puts back the instruction files, and the bodies of the loaded skills up to a cap, the oldest dropped first.
- It runs three kinds of hook. A hook before the compaction: its plain output becomes instructions for the summary. A hook after the compaction: its input holds the finished summary. A hook at the start of the session that goes on, with the matcher `compact`: its plain output is added to the new context.
- Each hook gets a JSON object on its standard input, with the id of the session, the working directory and, for a subagent, the id of the subagent. A hook before a compaction that ends with the exit code 2 blocks the compaction.

What the repo demands:

- The flow requires no session-start hook in any harness (`harness-support`).
- The tree check and CI run `agy plugin validate --strict`, and allow only its warning on `AGENTS.md`.
- CI has no secret, so no test starts a real Claude Code session.
- The scripts of the plugin need only `python3` and, for the ledger tool, a YAML parser.
- The reference documents under `docs/reference/` stand at their word cap: the tree check allows them no new text without a cut of the same size.

Four runnable checks of the explore stand in `evidence/` of this change folder. Each decision below that rests on one names it.

## Goals / Non-Goals

**Goals:**

- A session of the flow keeps its working state across a compaction, with no act of the owner.
- The hooks come with the plugin, and a set-up repo needs no change to get them.
- A fault in a hook never stops a compaction and never stops a step of the flow.

**Non-Goals:**

- No hook for `agy`.
- No test that starts a real session.
- No change to a step command or to another skill: no step reads a hook, and no step waits for one.

## Decisions

### The hook config stands in the manifest folder of Claude Code

The hook config is `.claude-plugin/hooks.json`, and `.claude-plugin/plugin.json` names it in a `hooks` field. The Antigravity manifest gets no such field; the tree check compares the two manifests only in the fields that both must hold.

Why: it is the only place that both validators accept. `agy plugin validate --strict` warns on `hooks/hooks.json` ("never loaded"), and it reads a `hooks.json` at the root of the plugin as a file of its own format and rejects it. With the config in the manifest folder, `agy` reports no new finding, `claude plugin validate --strict` lists the hooks, and the hooks fire from the plugin.

Not chosen: `hooks/hooks.json`, the usual place of a Claude Code plugin, and a `hooks.json` at the root.

Evidence: `evidence/01-plugin-hooks`.

### One script with three modes

The hooks are one Python script, `hooks/compaction.py`, with the modes `pre`, `start` and `post`. Each entry of the hook config runs `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/compaction.py" <mode>` with a timeout of 10 seconds. The script imports only modules of the standard library and calls `git`.

Why: the scripts of the plugin are Python, and the three modes share the reading of the input, the switch and the faults. The draft of the explore was bash with `jq`; `jq` would be a new dependency for each person who installs the plugin.

Not chosen: bash with `jq`, and three scripts.

### The hooks fire for a manual and an automatic compaction alike

The entries before and after a compaction hold no matcher, so they run for `/compact` and for an automatic compaction. The entry at the start of a session holds the matcher `compact`.

Why: the summary of a manual compaction loses the same facts. A runnable check showed that the three hooks of a plugin fire at an automatic compaction, that the summary follows the text of the first hook, and that the text of the third hook is in the context of the next turn.

One side fact of that check: when a headless process ends at the threshold, the hook before a compaction can run twice for one compaction. A hook that only prints a text is not harmed by that.

Evidence: `evidence/02-auto-trigger`.

### The two texts are fixed

The mode `pre` prints this text:

```text
Start the summary with a section headed "Session state". Copy each item below into it exactly as the conversation gives it. Write "none" for an item that the conversation does not hold.
- The name of this session, its role (worker, chief of staff, or none) and the name of the session that started it.
- The Inbox thread id and name, and the Board card id.
- The working directory, the worktree path and the branch.
- The run folder path and the name of the OpenSpec change.
- The step command in progress, the slice or task in progress, and what is finished.
- Each question that waits for the owner, with its message id.
- Each instruction that the owner typed in this conversation and that still applies.
- The next action.
```

The mode `start` prints this text, and one more line with the name of the session when its input holds a title:

```text
This session was just compacted. The summary is a lossy copy; the files are the record.
1. Read "Session state" in the summary.
2. In a run of the Idea to Code flow, read run.yaml and the ledger in the run folder that Session state names.
3. Load again each skill whose rules the next action needs. A worker loads idea-to-code:worker and idea-to-code:inbox first.
4. Read your Inbox thread with read_thread, so that each question reaches the owner once.
Then continue with the next action that Session state names.
```

Why: the owner reviewed both texts. A real compaction with them kept each seeded fact under "Session state". A first wording of the line on instructions, "each instruction of the owner that still applies", also pulled the standing rules of the instruction files into the summary; the line now names what the owner typed in the conversation.

Not chosen: a list of the runs in work of the project in the second text. The owner chose the fixed text; no real summary has lost the path of a run folder yet, and the saved summaries will show it when one does.

Evidence: `evidence/04-draft-texts`.

### How a hook finds the checkout and reads the switch

Each mode takes the working directory from its input and asks `git` for the root of that checkout. It reads `i2c.yaml` at that root. In a linked worktree, that is the file of the worktree.

The script reads the switch with a scan of the lines of the `parts` block: the line `compaction_hooks:` with the value `off` or `false` turns the hooks off. Every other state of the file means on, also a file with no such line. With no `i2c.yaml` at the root, or with no checkout at all, the hooks do nothing.

Why: a repo with no `i2c.yaml` is not set up; each step command stops there, so no run exists whose state the texts could keep. A scan of lines needs no YAML parser, so the hook works on a computer where only `python3` and `git` exist.

Not chosen: the reader of the check script (it stands in the folder of the setup skill, and a hook that imports it breaks when that file moves), and a YAML parser.

The workspace file above the checkout is not read: it holds only the switch of Plannotator.

### The switch is the first optional key of the parts block

`parts.compaction_hooks` takes `on` or `off`. The check script accepts a file without it. One switch covers the three hooks.

Why: the owner chose a switch that is on by default. Every other key of the `parts` block is required, and a new required key would make the check script fail in each repo that is set up, which stops each step command there.

Not chosen: a required key, which is a breaking release, and a key in the `agents` block, where an absent key keeps its default already but where nobody looks for the switch of a part.

`examples/i2c.yaml` shows the key with `on`, and `skills/setup/CONFIG.md` lists it. The setup command asks each switch of the `parts` block with the value of the example file as the recommended option, so it asks this switch too, and its skill text does not change.

### An event of the run file names its session

`ledger.py event` writes one more key into the event that it appends, `session`, as the last key of the event. The value is the environment variable `CLAUDE_CODE_SESSION_ID` in double quotes, and `null` when the variable is not set or is empty. An earlier event without the key stays as it is, and every command of the tool works on such a file as before.

Why: a hook gets only the id of its session, and a run file recorded no session. A shell command of a Claude Code session sees the id of the session in that variable, and a hook of the same session gets the same id; a runnable check showed that the three values are equal. The session belongs to the event and not to the run, because a run passes through several sessions.

Not chosen: one `session` key at the top of the run file; a file of pointers under the home folder, which is a second store to keep in step; and a guess from the one run in work, which is wrong when a chief of staff has several workers at work.

Not shown by the check: the value in the shell of a sub-agent. The design does not rest on it, because the hook takes the newest event that names its own session.

Evidence: `evidence/03-session-id`.

### How the mode post finds the run folder

The mode `post` finds the folder of the runs of the project as `RUN.md` of the grilling skill says: `<home>/.i2c/runs/<project>/`, where `<project>` is the full path of the primary checkout with each `/` turned into `-`. It asks `git` for the folder that all worktrees share, as the lines of Find the run folder do, so a session in a linked worktree finds the same folder.

It scans each `run.yaml` of that folder, line by line, for an event whose `session` is the id of its session, and takes the run whose latest such event is the newest. With no such run it writes nothing.

Why: a session holds at most one run in write work, and its newest event is the run it works on now. The scan needs no YAML parser: the ledger tool writes the file in a strict form.

Not chosen: a file in every run that names the session.

### The saved file

The file is `compactions/<time>-<trigger>.md` in the run folder, with the time in UTC as `20261207T210728Z` and the trigger `manual` or `auto`. The script creates the folder with rights for the person only, and the file too. When a file of that name exists, the script adds a counter to the name, so that it writes over none. Nothing in the plugin removes a saved file: the run folder is the record of the run, and only the owner removes it.

Why: the owner asked for a new file for each compaction, in the run folder. A summary holds conversation text, so nobody else on the computer may read it.

Not chosen: one file per session that grows, and a rule that deletes old files.

Propose moves only the ledger and `evidence/` out of a run folder, so the saved summaries stay under the home folder and reach no commit.

### Silence and faults

Each mode makes the same checks in the same order: it parses its input; it ends when the input names a subagent; it finds the checkout and reads the switch; then it acts. Each fault ends the script with the exit code 0 and an empty standard output: an input that is no JSON, a missing field, a `git` that fails, a folder that cannot be written. The script writes nothing to its standard error.

Why: the exit code 2 of a hook before a compaction blocks the compaction, and a text on the standard output of a broken run would reach the summary or the context.

Not chosen: a message on the standard error, which Claude Code shows to the person at each compaction of a session that the fault touches.

The calls of `git` of one run share one time budget, below the 10 seconds that the hook config gives a hook. When the budget is spent, the script treats the next call as a failed `git`: it ends with 0 and saves nothing. The owner asked for this at the result gate: the mode `post` makes up to four calls, and with a limit for each call alone a slow `git` could outlast the hook, which Claude Code then stops.

### Where the docs go

- `README.md`, the section on the plugin: it says today that the plugin has no hook. It gets the three hooks in two or three sentences, with the harness and the switch.
- `skills/setup/CONFIG.md`: the row of the new key, and the sentence that says which keys of the block are required.
- `examples/i2c.yaml`: the key with `on`, and its comment at the top.
- `skills/grilling/RUN.md`: `compactions/` in the layout, and `session` in the form of `run.yaml`.
- `skills/ledger/SKILL.md`: the line on `event`.

No text is added under `docs/reference/`: those documents stand at their word cap, and none of them is made false by the change.

Not chosen: a section on the hooks in `docs/reference/optional-parts.md`, which needs a cut of the same size in another reference document.

## Risks / Trade-offs

- [The model does not follow the instruction for the summary] → The second text still tells the agent to read the run files, which are the record. The saved summaries show how often it happens.
- [Claude Code changes the input or the meaning of a hook] → Each mode ends with 0 and prints nothing on a fault, so the flow goes on without the hooks. The tests of the change do not see such a change; the saved summaries stop, which the owner sees.
- [No test starts a real session] → The runnable checks of the explore showed the real behaviour once, by hand. They stay in `evidence/`, each with the command that runs it again.
- [Conversation text lands on the disk of each person who uses the plugin] → The owner chose it. The files stand under the home folder with rights for that person only, the switch turns them off, and the README says so.
- [A run from before the change] → Its events name no session, so no summary is saved until a step command appends an event.
- [The hook before a compaction can run twice] → It only prints a fixed text.
- [The text after a compaction costs context in a session that is no run of the flow] → It is seven short lines, and it is conditional in its own words ("In a run of the Idea to Code flow").

## Migration Plan

No step for a person who has the plugin. The change is a feature with no breaking part: an `i2c.yaml` from before the change passes the check script. To turn the hooks off, a project writes `parts.compaction_hooks: off`.

## Slices

### S1: The session of an event

Delivers: scenarios An event names its session, No session is known and A run file from before the session field.
Seam: the command line of `skills/ledger/ledger.py`, on a temporary run folder
Depends on: none
Done when: `event` writes `session` with the value of `CLAUDE_CODE_SESSION_ID` and `null` without it, appends to a run file whose events hold no `session`, `rename` and `autonomy set` work on that file, and the example lines of the ledger skill run in order.

### S2: The optional switch

Delivers: scenarios The switch of the compaction hooks is absent, The switch of the compaction hooks is stated and The switch of the compaction hooks holds another value.
Seam: the command line of `skills/setup/check_config.py`, on fixture repos under `maintainer/fixtures/check_config/`
Depends on: none
Done when: the check script passes on a file with no `parts.compaction_hooks`, on a file with `on` and on a file with `off`, fails and names the key on another value, still fails and names the key when `parts.side_steps` or `parts.plannotator` is missing, and passes on `examples/i2c.yaml` and on the repo.

### S3: The two texts

Delivers: scenarios A session is compacted, The facts of the section, An automatic compaction, The text after a compaction, A worker loads its rules first, The session has a name, The session has no name, The switch is off, The key is absent, A checkout that is not set up, A session in a subfolder, A subagent is compacted, The input is no JSON, The manifest names the hook config, The hooks of the two texts are in the config and agy finds no hook file.
Seam: the command line of `hooks/compaction.py`, and the hook config file `.claude-plugin/hooks.json`
Depends on: none
Done when: the modes `pre` and `start` print their texts in a set-up checkout, print nothing with the switch off, with no `i2c.yaml`, for a subagent and on an input that is no JSON, each with the exit code 0; the hook config holds the hook before a compaction and the hook at the start of a session with the matcher `compact`; the Claude Code manifest names the config; and the tree check passes.

### S4: The saved summary

Delivers: scenarios A session of a run is compacted, Two compactions of one session, Several runs name the session, A session with no run, A run from before the session field, The rights of a saved file, The checkout stays clean, No summary is saved with the switch off, No summary is saved in a checkout that is not set up, No summary is saved for a subagent, The summary cannot be written and The hook of the saved summary is in the config.
Seam: the command line of `hooks/compaction.py`, and the hook config file `.claude-plugin/hooks.json`
Depends on: S1, S3
Done when: the mode `post` writes one new file per compaction into `compactions/` of the run folder whose newest event names the session, with rights for the person only, writes nothing with no such run, with the switch off, with no `i2c.yaml` and for a subagent, ends with the exit code 0 when it cannot write, and the hook config holds the hook after a compaction.
