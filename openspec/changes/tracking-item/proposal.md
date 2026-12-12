## Why

This is the third of three changes of the workspace design. Work of several repos that is no enhancement ends today with one idea line for each repo, and nothing records it outside the thread. The key `repo.tracker` names a tracker, but no skill opens, writes or closes a tracking item. This change gives such work one tracking item: an issue on the git host that lists each repo, its change and its pull request.

## What Changes

- The block `workspace` gains the optional key `tracker`, of the form of `repo.tracker`: `kind: issues` and `place`, the repo of the issues. The config version becomes 6, after the version 5 of the Build change.
- Setup asks a fourth question in a workspace, on the tracker, and recommends the tracker of the workspace in a repo below it.
- The migration program moves the tracker between `repo` and `workspace` when it turns a file into the other kind.
- A run of the workspace whose file names a tracker writes one tracking item, only after the owner approves the list of repos, and each idea line names the item.
- A new skill, `/idea-to-code:tracking`, finds and reads the open tracking items: the count of each, and each merged pull request that is not ticked. The user and the agent pick one, and the pick starts its next step: the Idea phase in the repo of the next line, or the build of its parked change.
- The file `ITEM.md` of that skill holds the form of an item and the `gh` steps to write, join, tick and close one. No script and no hook writes an item.
- A change of an item names it in a `Part of` line, in its proposal and in its pull request. The session adds the pull request link to the line of its repo when the draft opens.
- A run in a repo whose file names a tracker can join an open item, and creates none.
- The owner ticks a line, or asks the agent to; the agent ticks only a merged pull request and closes the item after the last tick. No session lists the items at its start: the user invokes the tracking skill.
- With Plannotator on, each item is one Board initiative, and the card of each repo run of the item sits in it.

Out of scope: a tracking item as a file in a folder; a script or a hook for the item; a check of private repo names in a public tracker; a tick with no ask of the owner; a tracking item created from a run in a repo.

## User stories

- As the owner, I want work of several repos to have one issue that lists each repo and its pull request, so that no repo is forgotten.
- As the owner, I want one command that shows every open tracking item and starts the next step of the one I pick, so that I can pick up work of several repos.
- As the owner, I want the item written only after I approve the list of repos, so that the issue says what I agreed to.
- As the owner, I want each pull request of the work to name its item, so that a reviewer sees the whole.
- As the owner, I want to tick the item myself or ask the agent to, so that no tool writes to the issue on its own.
- As a developer of one repo, I want my change to join an open item from a lone clone, so that the repo stands alone.

## Capabilities

### New Capabilities

- `tracking-item`: the form of a tracking item, the tracking skill that lists the open items and starts the next step of a pick, the steps that write, join, tick and close an item, the `Part of` line, and its Board initiative.

### Modified Capabilities

- `project-config`: the block `workspace` names a tracker, and the tracker key is the switch of its part.
- `setup-command`: four questions in a workspace, the tracker recommended in a repo below, and `version: 6`.
- `config-migration`: the step to version 6, and the tracker moved between the two kinds.
- `workspace-routing`: a run of the workspace writes a tracking item when the workspace names a tracker.

## Impact

- `skills/setup/check_config.py`, `migrate_config.py`, `SKILL.md`, `CONFIG.md`, `MIGRATE.md`, and a record under `maintainer/fixtures/setup-version/6/`.
- `skills/tracking/SKILL.md` and `skills/tracking/ITEM.md` (new), `skills/grilling/WORKSPACE.md`, `skills/idea/SKILL.md`, `skills/pr/SKILL.md`, `skills/inbox/SKILL.md`.
- `examples/i2c.yaml`, `examples/workspace-guide.md`.
- The reference: `docs/reference/optional-parts.md`, `idea.md`, `ship.md`, `setup.md`; the table of method skills in `README.md`, and the skill list of `maintainer/check_tree.py`.
- No library. `gh` is used already by the pr skill.
- A repo or workspace set up at version 5 gets a line of news, and keeps working.
