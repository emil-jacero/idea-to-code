# Proposal

## Why

A long session of the flow compacts its conversation when the context window fills. The summary that replaces the conversation is a lossy copy: it can drop the name of the session, its Inbox thread, its Board card, its run folder and its next action. Claude Code also puts back only part of the skill text that the session had loaded, the oldest first to go, and the rules of a worker are the oldest. A session that loses these facts stops, asks the owner again, or works on without its rules.

The owner wants sessions that run across many compactions, and wants each person who installs the plugin to get the same behaviour.

## What Changes

- The plugin ships three hooks for Claude Code, in one script:
  - Before a compaction, a hook prints an instruction for the summary: start with a section headed "Session state" that holds the facts a session of the flow needs.
  - After a compaction, a hook prints a short text that tells the agent what to read again before its next action.
  - After a compaction, a hook saves the summary as a new file in the `compactions` folder of the run folder of the session's run.
- The ledger tool writes the id of the session into each event of the run file, so that a hook can find the run that its session works on.
- `i2c.yaml` gets one switch for the three hooks, `parts.compaction_hooks`. It is the first optional key of the `parts` block: a file without it passes the check script, and the hooks are then on.
- The README no longer says that the plugin has no hook, and the docs of the config keys and of the run folder name the new key, the new folder and the new field.

### Out of scope

- **`agy`.** The hooks are for Claude Code only. `agy` reads the hooks of a plugin from another file, in a format of its own, and nobody has looked up whether it has an event at a compaction. The owner asked for a note that `agy` is looked at later; a card on the Board holds it.
- **The size of the auto-compact window.** It is a setting of each person, not of the plugin.
- **A list of the runs in work in the text after a compaction.** The text is fixed.
- **A summary of a session with no run.** Such a session saves nothing.
- **Hooks at user level** for repos that do not enable the plugin.

## User stories

- As an owner, I want a session of the flow to keep its thread, its card, its run folder and its next action across a compaction, so that it goes on with the work without me.
- As an owner, I want each summary of a run saved in its run folder, so that I can read what a compaction kept and what it lost.
- As a person who installs the plugin, I want the hooks to come with the plugin, so that I set up nothing by hand.
- As a maintainer of a project, I want one switch in `i2c.yaml`, so that I can turn the hooks off and keep the plugin.
- As a person with a repo that is set up, I want my `i2c.yaml` to pass the check script after the update, so that no step command stops.

## Capabilities

### New Capabilities

- `compaction-hooks`: what the hooks of the plugin do before and after a compaction of a Claude Code session: the two texts, the saved summary, and when the hooks stay silent.

### Modified Capabilities

- `harness-support`: a new requirement binds the hooks of the plugin to Claude Code, and keeps `agy plugin validate --strict` free of a finding on a hook file.
- `project-config`: the `parts` block gets one optional switch, `compaction_hooks`; every other key of the block stays required.
- `ledger-tool`: `event` writes the id of the session into the event that it appends.

## Impact

- **New files:** `hooks/compaction.py` (the hook script) and `.claude-plugin/hooks.json` (the hook config).
- **Changed files:** `.claude-plugin/plugin.json` (names the hook config), `skills/ledger/ledger.py` (the session of an event), `skills/setup/check_config.py` (the optional key).
- **Docs:** `README.md`, `skills/setup/CONFIG.md`, `examples/i2c.yaml`, `skills/grilling/RUN.md`, `skills/ledger/SKILL.md`.
- **Tests:** new tests for the hook script and the hook config, and added tests for the ledger tool and the check script, under `maintainer/`.
- **Dependencies:** none new. The hook script needs `python3` and `git`, which the flow needs already.
- **People who installed the plugin:** nothing breaks. After the update, a Claude Code session in a repo that is set up gets the two texts at each compaction, and a run started after the update gets its summaries saved. Conversation text is then written under the home folder of the person, outside every repo.
- **Runs from before the update:** their events name no session, so no summary is saved for them until a step command appends a new event.
