# Design

## Context

The first change of the workspace design gave `i2c.yaml` its kind blocks: a file holds `version`, `global` and exactly one of `repo` and `workspace`. The block `workspace` holds no key, and the workspace file is the `i2c.yaml` in the folder that holds the main checkout of a repo. Setup has one path: it stops in a folder that is no git repo, and in any git folder it writes what a repo needs. The config file is at version 3 since the wider research rule.

Three facts that the design rests on, each settled by a side step:

- **What earlier setups left.** Of the owner's three workspaces, one holds what a repo setup writes: an old-form `i2c.yaml` with the keys of a repo, `openspec/` with only its config and `verify.md`, twelve generated OpenSpec skills under `.agents/skills/` and `.claude/skills/`, and the build line and the verify line in `AGENTS.md`. Every file is untracked: the folder is a git repo with no commit. Its `openspec/` holds no change and no spec. The other two hold a workspace file or nothing of setup. See `evidence/01-workspace-inventory/`.
- **`agy` reads no guide above its git root.** It loads `AGENTS.md` from the working folder up to the root of its git repo, and stops there; Claude Code loads every folder above. So a rule that must hold in a child repo cannot live only in the workspace guide: the skills read the workspace file. See `evidence/02-agy-parent-guide/`.
- **A store at the workspace root works, with a limit.** OpenSpec registers a workspace repo whose root holds `openspec/` as a store, and a child whose `openspec/` holds only a config with a `store:` line resolves it. A child with a full `openspec/` of its own, as every repo that setup made, ignores that line: only `--store <id>` reaches the store. So the skills keep naming a store by its id. See `evidence/03-store-at-workspace-root/`.

## Goals / Non-Goals

**Goals:**

- A workspace, also a plain folder, gets its own path in setup, with no question of a repo.
- The block `workspace` names the OpenSpec store, and nothing else.
- The residue of an earlier setup is removed by a program, after one list and one yes, and a wrong kind can be undone the same way.
- A step command started in a workspace names the repo of the work and runs there.
- Every term and decision that a repo needs stays in the repo or in the store.

**Non-Goals:**

- The tracking item and its key: the third change of the workspace design.
- A workspace inside a workspace, and the chief of staff at a workspace root.
- How an entry is written in the OpenSpec store.

## Decisions

The decisions of this change, with their reasons and what was not chosen, are in `decisions.md`.

## Risks / Trade-offs

- **The cleanup deletes files that git may not hold.** The program removes only a fixed list of what setup writes, after `--yes`, and refuses an `openspec/` folder that holds work. Its tests read the files that remain.
- **The list names what setup writes today.** An item that an older release wrote and the list does not name stays in the folder. The owner sees the list before the yes and can remove such an item by hand.
- **Two repos that share a term each define it.** The owner chose this so that each repo stands alone for its outside developers.
- **The run folder of a workspace hangs on its path.** A workspace that moves loses its runs, as a repo does today.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The check script | the command line of `skills/setup/check_config.py`, run on fixture folders of a workspace file and a repo below it | the exit code and each finding on `workspace.openspec_store` and on version 4 | what a skill does with the value | none |
| The migration program | the command line of `skills/setup/migrate_config.py`, on temporary copies of fixture folders | the step to version 4, the list of `--dry-run`, that `--yes` removes exactly that list, the refusal of an `openspec/` with work, `--kind repo`, and that a second run finds nothing | whether the session shows the list and waits for the yes | the file system, real, in a temporary folder |
| The setup skill | the text of `skills/setup/SKILL.md` and `CONFIG.md`, read by the text tests | the kind of a folder, a plain folder, the three questions, the files written and not written, the call of the cleanup with one yes, and the store recommended in a repo below | what a session does with the text | none |
| The migration guide | the text of `skills/setup/MIGRATE.md`, read by `maintainer/test_migrate_guide.py` | the section of version 4 and the order trial run, one yes, removal | what a session does with it | none |
| The routing from a workspace | the text of `skills/grilling/WORKSPACE.md`, `RUN.md` and the idea, build and verify skills, read by the text tests | the sort, the repo named before the checks of the start, the run of a workspace and its run folder, and that the flow writes nothing into a workspace | a live session in a plain folder | none |
| The domain-modeling skill | the text of `skills/domain-modeling/SKILL.md`, read by a text test | that a repo with no rule names the store of its workspace, and that its own rule wins | a live capture | none |
| The reference documents | the docs pass and `maintainer/test_reference_docs.py` | broken links and the presence of the workspace section | whether each sentence is true, which verify reads | none |

## Interface sheet

Settled at Program design.

### The check script

- Command: `python3 skills/setup/check_config.py --root <folder>`, and `--keys` for the list of keys.
- It reads the workspace file above the main checkout of `<folder>` as today. The block `workspace` accepts one key, `openspec_store`, as text; any other key in it is a finding that names the key.
- The current version is 4. A file of version 1, 2 or 3 exits 0 with one line that starts with `news:`.
- Exit 0: well formed. Exit 1: one line per finding, with the file, the key and what it accepts. Exit 2: no `i2c.yaml`.
- It hides how a value is checked.

### The migration program

- Command: `python3 skills/setup/migrate_config.py --root <folder> [--kind workspace|repo] [--keep-openspec] [--dry-run] [--yes] [--set <key>=<value> ...]`.
- `--kind workspace`: the file becomes a workspace file, and the cleanup list holds what setup writes only into a repo: the block `repo`, `openspec/`, the folders `openspec-*` that are no link and the file `.openspec-target` under `.agents/skills/`, the folders or links `openspec-*` under `.claude/skills/`, the build line and the verify line word for word in `AGENTS.md` and `CLAUDE.md`, and each folder that the removal leaves empty.
- `--kind repo`: the file becomes a repo file, with the switches of a repo at the defaults of `examples/i2c.yaml`, and the list holds the two sections of the workspace guide as setup wrote them. A section counts as written by setup when its heading is one of the two headings of `examples/workspace-guide.md` and it holds each fixed line of that section of the template; the rows of the table of repos, which setup fills in for each workspace, are not compared. A section of the same heading that lacks a fixed line is the owner's, and stays.
- `--keep-openspec`: `openspec/` stays out of the list.
- Without `--kind`: the kind of the file stays, and there is no cleanup list.
- Order: `--dry-run` prints the moves and the list, then `--yes` acts. A second run prints no list.
- Exit 0: a run leaves the file current, with the list empty or removed; a dry run leaves the file as it was. Exit 1: nothing written; the causes of today, and an `openspec/` that holds a change other than `archive/` or a spec, named, without `--keep-openspec`. Exit 2: no `i2c.yaml`. Exit 3: nothing written; a value is needed, or the list is not empty and `--yes` is missing, printed as `needs: --yes`.
- It hides the steps of each version and how an item is found.

### The setup skill

- `/idea-to-code:setup` in a folder: it names the kind first, then takes the path of a workspace or of a repo.
- In a workspace: three questions, the files it writes and does not write, the conversion through the migration program with one yes, and the child repos with no `i2c.yaml` at its end.
- In a repo below a workspace: the question on the store recommends the store of the workspace.

### The migration guide

- `skills/setup/MIGRATE.md`, section `## Version 4`, in the six parts of every section.
- Its cleanup steps: the trial run with `--kind workspace --dry-run`, the whole list to the owner, one yes, the run with `--yes`; the question on an `openspec/` folder that the program refuses.

### The routing from a workspace

- `skills/grilling/WORKSPACE.md`: the test of a workspace (the folder holds an `i2c.yaml` with the block `workspace`), the sort, the repo of the work, the run of a workspace, and the rule that the flow writes nothing into a workspace.
- The idea, build and verify skills name it before the checks of their start.
- `skills/grilling/RUN.md`: the run folder of a run of the workspace.

### The domain-modeling skill

- `skills/domain-modeling/SKILL.md`: below a workspace that names `workspace.openspec_store`, and with no `repo.rules.decision_records.cross_repo_decisions`, a decision that binds several repos is named as an open next step for that store. The repo's own rule wins.

### The reference documents

- `docs/reference/setup.md`, `optional-parts.md`, `idea.md` and `build.md`, as the Docs section lists.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- How to set up a workspace, also a plain folder, and what setup writes there: `docs/reference/setup.md`.
- The key `workspace.openspec_store`, and that a workspace stores no term and no decision: `docs/reference/optional-parts.md`, section on many repos in one workspace, and `skills/setup/CONFIG.md`.
- What a step command does when it starts in a workspace, and the run of a workspace: `docs/reference/idea.md` and `docs/reference/build.md`.
- The cleanup of a workspace set up as a repo, and `--kind repo`: `docs/reference/setup.md`.

### Changed

- The block `workspace` holds a key now: search for "holds no key in this version" and "an empty block".
- The workspace root may hold the plan of work that spans repos, through its store: search for "Nothing that the flow needs may live only at the workspace root".
- The current version is 4: search for "version: 3" and "The current version is 3".
- The step commands name the repo first in a workspace: search for "first resolves which repo" and "first names the repo".

### Retired

none

### Removed

none

## Slices

### S1: A workspace file names its store at version 4

Delivers: project-config "The block workspace names the OpenSpec store" (each scenario), "The check script checks the workspace file"; config-migration "The step to version 4" (each scenario), "A migration program takes a config file to the current version", "The first step moves each key to its home", "A migration guide holds one section per version" (The section of version 4), "Each step of the program has a test on an old file" (The step to version 4), "The second step changes only the line of the version", "The third step changes only the line of the version"; setup-command "Setup writes the current version".
Seam: The check script; The migration program; The migration guide; The setup skill
May affect: maintainer/test_check_config.py, maintainer/test_migrate_config.py, maintainer/test_migrate_guide.py, maintainer/test_setup_version.py, maintainer/test_setup_choices.py, maintainer/test_config_doc.py, maintainer/test_readme.py, maintainer/test_workflow_html.py
Depends on: none
Done when: the check script passes on a workspace file of version 4 that names its store and fails on `workspace.glossary`, and the program takes a file of version 3 to version 4 with no other byte changed.
Evidence: evidence/03-store-at-workspace-root/README.md, that the skills name a store by its id (outside tool)

### S2: The two kinds of the migration program

Delivers: config-migration "The program turns a file into the kind of its folder", "The program removes what an earlier setup wrote into a workspace", "The cleanup waits for one yes", "The program keeps an openspec folder that holds work", "The repo kind turns a workspace file into a repo file", and "A migration guide holds one section per version" (The cleanup of version 4). The removal of the two guide sections by `--kind repo` is built in S3, after the template that it reads.
Seam: The migration program; The migration guide
May affect: maintainer/test_migrate_config.py, maintainer/test_migrate_guide.py
Depends on: S1
Done when: on a copy of a workspace set up as a repo, `--kind workspace --dry-run` lists each item and changes no byte, and `--yes` removes exactly that list and leaves `.claude/settings.json` and `## Text rules` unchanged.
Evidence: evidence/01-workspace-inventory/README.md, what an earlier setup wrote into a workspace

### S3: Setup in a workspace

Delivers: setup-command "Setup names the kind of a folder first", "Setup asks three choices in a workspace", "Setup writes only the files of a workspace", "Setup names the child repos that are not set up", "Setup converts a folder of the wrong kind", "Setup recommends the store of the workspace in a repo below", and from the fix rounds after verify "Setup asks the kind of a repo with a workspace file", "Setup leaves a workspace that is set up", "Setup leaves a section of the owner in the guide of a workspace"; config-migration "The repo kind removes what setup writes only into a workspace".
Seam: The setup skill; The migration program
May affect: maintainer/test_setup_choices.py, maintainer/test_setup_stop.py, maintainer/test_setup_trim.py, maintainer/test_setup_version.py, maintainer/test_config_doc.py, maintainer/test_repo_block.py, maintainer/test_migrate_config.py
Depends on: S2
Done when: the text tests find the kind of a folder before the first question, the three questions of a workspace, the files that setup writes and does not write there, and the conversion with the trial run and one yes; and on a copy of a folder set up as a workspace by mistake, `--kind repo --yes` removes the two sections that `examples/workspace-guide.md` gives, with a filled table of repos, and leaves a section of the owner's own.
Evidence: evidence/01-workspace-inventory/README.md, what setup wrote in three workspaces; evidence/02-agy-parent-guide/README.md, that a child repo in agy never reads the workspace guide (outside tool)

### S4: The routing from a workspace

Delivers: workspace-routing "A step command started in a workspace names where the work goes", "The Idea phase sorts an idea that starts in a workspace", "A run of the workspace holds the Idea phase of work of several repos", "The flow writes nothing into a workspace repo"; run-folder "A run of the workspace has its run folder".
Seam: The routing from a workspace
May affect: maintainer/test_idea_skill.py, maintainer/test_ledger_skill.py, maintainer/test_inbox_skill.py, maintainer/test_skill_links.py
Depends on: S1
Done when: the text tests find the test of a workspace and the sort in `skills/grilling/WORKSPACE.md`, its name in the starts of the idea, build and verify skills, and the run folder of a workspace in `RUN.md`.
Evidence: evidence/02-agy-parent-guide/README.md, that the rules of the routing stand in the skills and not only in the workspace guide (outside tool)

### S5: The store of the workspace for a cross-repo decision

Delivers: project-config "A cross-repo decision below a workspace names the store of the workspace".
Seam: The domain-modeling skill
May affect: maintainer/test_repo_block.py, maintainer/test_idea_skill.py
Depends on: S1
Done when: the text test finds in the domain-modeling skill that a repo with no rule on cross-repo decisions names the store of its workspace, and that the repo's own rule wins.
Evidence: none
