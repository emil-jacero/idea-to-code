# Proposal

## Why

A workspace is a folder that holds the checkouts of several repos, each with its own git history, and no product code of its own. It may be a git repo or a plain folder. Today the flow has no path for it. Setup treats any git folder as one repo: in a workspace it asks the twenty questions of a repo and writes `openspec/`, the generated skills, the build line and the keys of one repo, and in a plain folder it stops. One workspace of the owner holds that residue today, untracked. The block `workspace` of the config file holds no key, so a workspace cannot name the OpenSpec store of its enhancements. No step command says what to do when a session starts in a workspace.

This is the second of three changes of the workspace design. The first gave the config file its kind blocks (version 1). This one gives the workspace its own path. The third adds the tracking item of work that spans repos.

## What Changes

- The block `workspace` names one place: `workspace.openspec_store`, the id of the OpenSpec store, as text. A workspace stores no term and no decision: a decision that binds several repos goes to the store, a tracking issue or nowhere, and a term goes to the glossary of each repo that uses it.
- The config file goes to version 4, with a step of the migration program, a section of the migration guide and a record.
- The migration program gets two kinds. `--kind workspace` turns a repo file into a workspace file and lists what setup writes only into a repo: the block `repo`, `openspec/`, the generated OpenSpec skills and their links, and the build line and the verify line of the guide. `--kind repo` is its mirror: it turns a workspace file into a repo file and lists the two sections of the workspace guide. `--dry-run` lists, nothing goes without `--yes`, and an `openspec/` folder that holds a change or a spec is refused unless `--keep-openspec` keeps it.
- Setup names the kind of a folder first. In a workspace, also a plain folder, it asks three questions (Plannotator, the autonomy and the OpenSpec store) in place of the questions of a repo, and writes the workspace file, the two sections of the workspace guide, the `CLAUDE.md` line and the plugin in `.claude/settings.json`. It converts a folder that an earlier setup set up as the wrong kind, with one list and one yes. In a repo below a workspace, it recommends the store of the workspace.
- Idea, build and verify, started in a workspace, sort the work first: an enhancement goes to the OpenSpec store, one change goes to its repo and runs there with that repo's own config. Work of several repos that is no enhancement gets one run of the workspace for its Idea phase, which writes no change and ends with one idea line per repo; each repo then runs its own change, one at a time.
- Below a workspace that names a store, a repo with no rule of its own on cross-repo decisions names the store of its workspace as the place for such a decision. A repo's own rule wins.
- The reference documents describe the workspace.

Out of scope: the tracking item and its key (the third change); a workspace inside a workspace; the chief of staff at a workspace root; how an entry is written in the OpenSpec store.

## User stories

- As an owner, I want to set up a plain folder of repos as a workspace, so that a session started there reaches the flow.
- As an owner, I want setup in a workspace to ask only what a workspace holds, so that I answer no question of one repo.
- As an owner, I want the residue of an earlier setup removed from a workspace after one look at the list, so that no repo file stays where no repo lives.
- As an owner, I want a step command started in a workspace to name the repo of the work and run there, so that each change is planned and built in the repo that holds its code.
- As an outside developer of one repo, I want every term and decision that the repo needs inside the repo, so that a lone clone stands alone.

## Capabilities

### New Capabilities

- `workspace-routing`: what a step command does when a session starts in a workspace, the run of a workspace, and what the flow writes into a workspace.

### Modified Capabilities

- `project-config`: the block `workspace` names the OpenSpec store; the default place of a cross-repo decision below a workspace.
- `config-migration`: version 4, and the two kinds of the migration program with the cleanup.
- `setup-command`: the kind of a folder, the path of a workspace, the conversion, and the store recommended in a repo below.
- `run-folder`: the run folder of a run of a workspace.

## Impact

- `skills/setup/`: `check_config.py`, `migrate_config.py`, `SKILL.md`, `CONFIG.md`, `MIGRATE.md`.
- `examples/`: `i2c.yaml` (version 4), a new `workspace-guide.md`.
- `skills/grilling/`: a new `WORKSPACE.md`, and `RUN.md`; the idea, build and verify skills point at `WORKSPACE.md`.
- `skills/domain-modeling/SKILL.md`.
- `maintainer/`: the tests and fixtures of the check script, the migration program and the version record of version 4.
- `docs/reference/`: `setup.md`, `optional-parts.md`, `idea.md`, `build.md`.
- Every repo and workspace that is set up migrates its config file to version 4. A file of version 3 still works.
