## Context

Third and last change of the workspace design of 2026-12-09. The first change gave `i2c.yaml` its kind blocks, and the second gave a workspace its own path and the run of the workspace. Today that run ends with the repos in merge order and one idea line for each, and nothing records the work outside the thread. The repo key `repo.tracker` exists since the first change, but it only adds a track question: no skill opens, writes or closes a tracking item. Only `docs/reference/optional-parts.md` describes one.

The settled design asked for one script for every write, a list at the start of each session, a tick when a pull request merges, and items as issues or files. The owner's answers in this run made it smaller: issues only, no script, no list at the start (the owner names the item or asks for the open ones), and the owner ticks a line or asks the agent to.

This change takes config version 6. The Build change takes version 5 and merges first.

## Goals / Non-Goals

**Goals:**

- The key `workspace.tracker`, of the form of `repo.tracker`, at config version 6, and the fourth question of setup in a workspace.
- A run of the workspace that writes one tracking item after the owner approves the list of repos, and idea lines that name it.
- One text, `skills/grilling/TRACKING.md`, with the form of an item and the `gh` steps to write, find, join, tick and close one.
- A change of an item names it in a `Part of` line, and the session adds its pull request link to the item at the draft.
- One Board initiative per item.

**Non-Goals:**

- A script or a hook that writes or lists items.
- A tracking item as a file in a folder.
- A check that keeps a private repo name out of a public tracker: the agent takes care.
- A tick when a pull request merges with no ask of the owner.
- A tracking item created from a run in a repo.
- A store correction line in the item.

## Decisions

The decisions of this change, with their reasons and the options not taken, stand in `decisions.md`.

## Risks / Trade-offs

- [The agent edits an issue body by hand, and could drop the line of another session] → The text says to read the body before each edit and to change one line only; the repos of an item run one at a time, so two sessions do not write one item at once.
- [A private repo name can reach a public issue] → The owner chose no check. The form names repos by name, and the agent decides.
- [The plan is written against the specs before the Build change merges, and the Build change modifies the same requirements of the migration] → Each modified requirement has a claim; the claim check of the build lists each one whose spec changed, and the change is refined before its first slice.
- [GitHub search can miss a new issue for a moment] → The owner names an item, or asks again.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The check script | the command line of `skills/setup/check_config.py`, run on fixture folders of a workspace file and a repo below it | the exit code and each finding on `workspace.tracker` and on version 6 | what a skill does with the value | none |
| The migration program | the command line of `skills/setup/migrate_config.py`, on temporary copies of fixture folders | the step to version 6, and that `--kind workspace` and `--kind repo` move the tracker | whether the session runs it | the file system, real, in a temporary folder |
| The migration guide | the text of `skills/setup/MIGRATE.md`, read by `maintainer/test_migrate_guide.py` | the section of version 6 in its six parts | what a session does with it | none |
| The setup skill | the text of `skills/setup/SKILL.md` and `CONFIG.md`, read by the text tests | the fourth question of a workspace, its recommendation, the key it writes, and the tracker recommended in a repo below a workspace | what a session does with the text | none |
| The tracking item text | the text of `skills/grilling/TRACKING.md`, read by a new text test | the form, issues only, no state line, the `gh` command of each step, the read before an edit, the find command, the `Part of` line, and the tick and the close only when the owner asks | a live write on the git host | none |
| The item on the git host | Not proven by a test | nothing | No code of the change runs `gh`: an agent runs the commands that the text gives, and the suite runs no agent. The first real item is the proof. | the git host |
| The routing from a workspace | the text of `skills/grilling/WORKSPACE.md` and `examples/workspace-guide.md`, read by `maintainer/test_workspace_routing.py` | the item written after the owner's approval when `workspace.tracker` exists, the idea lines with `Part of`, and the ending of today with no tracker | a live session | none |
| The Idea phase in a repo | the text of `skills/idea/SKILL.md`, read by `maintainer/test_idea_skill.py` | the track question with `repo.tracker` that joins an open item and offers no new one, and the `Part of` line of the proposal | a live run | none |
| The pr skill | the text of `skills/pr/SKILL.md`, read by a text test | the `Part of` line as the last line of the body before a squash footer, and the link written to the item at the draft | a live pull request | none |
| The Board initiative | the text of `skills/inbox/SKILL.md`, read by `maintainer/test_inbox_skill.py` | one initiative per item, made by the run of the workspace, and the card of a repo run that names it | the live Board | none |
| The reference documents | the docs pass and `maintainer/test_reference_docs.py` | broken links and the presence of the tracker section | whether each sentence is true, which verify reads | none |

## Interface sheet

Settled at Program design.

### The check script

- Command: `python3 skills/setup/check_config.py --root <folder>`, and `--keys` for the list of keys.
- The block `workspace` accepts two keys: `openspec_store`, as text, and `tracker`, a mapping of `kind` and `place`. `kind` accepts `issues` only; `place` is text; both are required with `tracker`. A finding names `workspace.tracker`, `workspace.tracker.kind` or `workspace.tracker.place`, as the findings on `repo.tracker` name its keys.
- The current version is 6. A file of version 1 to 5 exits 0 with one line that starts with `news:`.
- Exit 0: well formed. Exit 1: one line per finding, with the file, the key and what it accepts. Exit 2: no `i2c.yaml`.
- It hides how a value is checked.

### The migration program

- Command: `python3 skills/setup/migrate_config.py --root <folder> [--kind workspace|repo] [--keep-openspec] [--dry-run] [--yes] [--set <key>=<value> ...]`, as today.
- The step to version 6 changes no key and needs no value.
- `--kind workspace` moves `repo.tracker` to `workspace.tracker`, and `--kind repo` moves `workspace.tracker` to `repo.tracker`, each printed as a move, as `openspec_store` is today.
- Exit codes as today: 0 current, 1 cannot migrate, 2 no `i2c.yaml`, 3 a value or `--yes` is needed.
- It hides the steps of each version.

### The migration guide

- `skills/setup/MIGRATE.md`, section `## Version 6`, in the six parts of every section: no question, and no value for the step.

### The setup skill

- In a workspace: four questions, the fourth on the tracker. It asks the repo of the issues as `owner/repo`, or none, which writes no key. It recommends the place that the `repo.tracker` of the child repos names when they all name one place, else none.
- In a repo below a workspace that names `workspace.tracker`: the question on `repo.tracker` recommends that place.
- It writes `version: 6`.

### The tracking item text

- `skills/grilling/TRACKING.md`, five sections, each with its `gh` command:
  - The item: the form of the body, with `## Repos, in merge order` and `## Not affected`, a repo line `- [ ] <repo>: <what changes there> · change <name> · <pull request link>`, and no state line.
  - Find the open items: `gh issue list --repo <place> --state open --search '"Repos, in merge order" in:body'`, then the count of ticked lines of each, such as `2 of 5 repos merged`.
  - Write an item: after the owner approves the list of repos, `gh issue create --repo <place> --title <title> --body-file <file>`.
  - Join an item: the `Part of <item URL>` line, and at the draft `gh issue view <item> --json body`, then `gh issue edit <item> --body-file <file>` with the change name and the link on the line of the repo.
  - Tick and close: only when the owner asks; `gh pr view <link> --json state` first, a tick only on `MERGED`, and `gh issue close <item>` after the last tick.
- Its readers: the routing from a workspace, the track question of the Idea phase in a repo, and the pr skill.
- It hides nothing: it is the steps themselves.

### The routing from a workspace

- `skills/grilling/WORKSPACE.md`, A run of the workspace: with `workspace.tracker`, the list of repos to the owner, the item written by TRACKING.md only after the owner approves the list, the Board initiative, and idea lines of the form `<repo>: <idea> · Part of <item URL>`. With no `workspace.tracker`, the ending of today.
- `examples/workspace-guide.md`: the third place of the work names the tracking item.

### The Idea phase in a repo

- `skills/idea/SKILL.md`, The track: with `repo.tracker`, one question whether the work is part of an open item in that place; the owner names the item or asks the agent to read the open items by TRACKING.md; no new item is offered. An idea that names an item gives the change its `Part of` line, the last line of the Why section of `proposal.md`.

### The pr skill

- `skills/pr/SKILL.md`: a change that is part of an item ends its body with `Part of <item URL>`, before a squash footer. At the draft, the session adds the change name and the link of the pull request to the line of its repo, by Join an item of TRACKING.md.

### The Board initiative

- `skills/inbox/SKILL.md`, The Board: the run of the workspace makes one initiative named by the title of the item, after the item is written; the card of a repo run whose idea names the item names that initiative.

### The reference documents

- `docs/reference/optional-parts.md`, `idea.md`, `ship.md` and `setup.md`, as the Docs section lists.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- How a tracking item looks and how it is written, found, joined, ticked and closed: `docs/reference/optional-parts.md`, in the section on the tracker.
- The fourth question of setup in a workspace, and the key `workspace.tracker`: `docs/reference/setup.md`.

### Changed

- The list of open items is no step of the start of the Idea phase: the owner names the item or asks for the open ones. Search `lists the open` in `docs/reference/idea.md`.
- The tick and the close come from the owner, not from the session that merges. Search `merges the last pull request` and `three writes` in `docs/reference/optional-parts.md` and `docs/reference/ship.md`.
- A run of the workspace writes a tracking item when the workspace names a tracker. Search `run of the workspace` in `docs/reference/idea.md` and `docs/reference/optional-parts.md`.

### Retired

- `Store correction` as a line of the tracking item.

### Removed

none

## Slices

### S1: A workspace names its tracker at version 6
Delivers: project-config, The block workspace names the OpenSpec store and the tracker (A workspace with a tracker; A workspace tracker of another kind; A workspace tracker with no place; and its scenarios of the store, kept); config-migration, The step to version 6 (each scenario), and the scenarios of version 6 in A migration program takes a config file to the current version, The first step moves each key to its home, A migration guide holds one section per version, Each step of the program has a test on an old file, The second step changes only the line of the version, The third step changes only the line of the version and The step to version 4; config-migration, The program turns a file into the kind of its folder (A repo file with a tracker in a workspace) and The repo kind turns a workspace file into a repo file (A workspace file with a tracker in a repo); setup-command, Setup writes the current version (A fresh repo)
Seam: The check script; The migration program; The migration guide
May affect: maintainer/test_check_config.py; maintainer/test_migrate_config.py; maintainer/test_migrate_guide.py; maintainer/test_setup_version.py; maintainer/test_setup_workspace.py; maintainer/test_config_doc.py
Depends on: none
Done when: the check script passes on a workspace file with `workspace.tracker` of kind `issues` and a place at version 6, fails and names the key on kind `files`, and the migration program takes a version 5 file to version 6 with each other byte kept.
Evidence: none

### S2: A run of the workspace writes a tracking item
Delivers: tracking-item, A tracking item is one issue of a set form (A new item of two repos; The text of the item); workspace-routing, A run of the workspace writes a tracking item when the workspace names a tracker (A workspace with a tracker; No approval of the list; A workspace with no tracker)
Seam: The tracking item text; The routing from a workspace
May affect: maintainer/test_workspace_routing.py; maintainer/test_setup_version.py
Depends on: S1
Done when: `skills/grilling/TRACKING.md` gives the form of an item with no state line and `gh issue create`, and `WORKSPACE.md` writes the item only after the owner approves the list and ends each idea line with `Part of`.
Evidence: none

### S3: Setup asks for the tracker of a workspace
Delivers: setup-command, Setup asks four choices in a workspace (The questions of a workspace; A workspace with a tracker; The child repos name one tracker; No tracker); setup-command, Setup recommends the tracker of the workspace in a repo below (A repo below a workspace with a tracker)
Seam: The setup skill
May affect: maintainer/test_setup_workspace.py; maintainer/test_setup_choices.py
Depends on: S1
Done when: the setup skill asks four questions in a workspace, the fourth on the tracker with its recommendation, and recommends `workspace.tracker` for `repo.tracker` in a repo below.
Evidence: none

### S4: A repo run joins a tracking item
Delivers: project-config, A key that names a place or a command is the switch of its part (The repo names a tracker; and its other scenarios, kept); tracking-item, The agent lists the open items when the owner asks (The owner asks; A session starts); tracking-item, A change of an item names it (The proposal of a change of an item; The draft of a change of an item); tracking-item, No script and no hook writes a tracking item (An edit of one line)
Seam: The tracking item text; The Idea phase in a repo; The pr skill
May affect: maintainer/test_idea_skill.py
Depends on: S2
Done when: the track question of a repo with `repo.tracker` joins an open item and offers no new one, the proposal and the pull request body carry the `Part of` line, and the pr skill adds the link to the item at the draft after a read of the body.
Evidence: none

### S5: The tick, the close and the Board initiative
Delivers: tracking-item, The owner starts each tick and the close (The owner asks for a tick of a merged pull request; The pull request is still open; The last line; No ask); tracking-item, An item is one Board initiative (A run of the workspace writes an item; A repo run of the item)
Seam: The tracking item text; The Board initiative
May affect: maintainer/test_inbox_skill.py
Depends on: S4
Done when: TRACKING.md ticks a line only when the owner asks and only a merged one, closes the item after the last tick, and the inbox skill names one initiative per item and the card of a repo run in it.
Evidence: none
