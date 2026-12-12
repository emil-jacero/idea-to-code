# What earlier setups wrote in three workspaces

A read-only inventory, made on 2026-12-11 by a sub-agent of the Idea run `workspace`. Nothing was written in the three folders. The names of the owner's projects are replaced: workspace A, B and C.

## Question

What did earlier versions of setup write into a folder that holds the checkouts of several repos, when they treated it as one repo? The migration of this change removes it.

## Workspace A: a git repo with no commit, set up as a repo on 2026-12-08

- The folder is a git repo of its own, with no commit: every file is untracked.
- `i2c.yaml` of the old form, with no `version`: `parts` (with `many_repos: on`, `enhancement_store: off`, `tracker_issues: off`, `glossary_and_decision_records: on`, `specs: on`, `side_steps: on`, `check_scripts: off`, `commit_type_releases: off`, `plannotator: on`), `gates` (plan and result on), a full `rules` block (commit, release, pull request, merge, decision records, `written_standards: []`) and `agents.autonomy: run`.
- `openspec/`: `config.yaml` (its `context:` calls the folder the workspace root), `verify.md`, `specs/` with only `.gitkeep`, `changes/` with only `archive/.gitkeep`. No change and no spec.
- Twelve generated OpenSpec skills under `.agents/skills/` (and a `.openspec-target` file), with the same twelve under `.claude/skills/`.
- `.claude/settings.json`: the marketplace and the plugin.
- `AGENTS.md`: a heading, the build line, the verify line and `## Text rules`. `CLAUDE.md`: the line `@AGENTS.md`.
- Two child folders are git repos. Neither has an `i2c.yaml`.

## Workspace B: a git repo, set up by accident on 2026-12-11

- The folder is a git repo with history. A commit of 2026-12-11 adds `i2c.yaml` and drops a rules file of the project.
- `i2c.yaml` is a workspace file of version 1: `global.plannotator: on`, `global.autonomy: run`, `workspace: {}`.
- No `openspec/` folder and no generated OpenSpec skill at the top. `.claude/commands/opsx/` holds twelve OpenSpec command files from 2026-11-23, older than the flow's setup.
- `.claude/settings.json`: the marketplace and the plugin.
- `AGENTS.md` written by hand: a layout of the repos, the rules of the workspace, `## Text rules`. No build line and no verify line. No `CLAUDE.md`.
- 18 child folders are git repos. Ten have an `i2c.yaml` of version 1; eight have none. One child repo is an OpenSpec store of enhancements.

## Workspace C: a plain folder

- No git repo, no `i2c.yaml`, no `openspec/`.
- `CLAUDE.md` written by hand: a routing table of the repos.
- `.claude/settings.json` enables the plugin, with no marketplace key.
- 12 child folders are git repos. One has an `i2c.yaml` of the old form, with no `version`; eleven have none.

## Finding

- Only workspace A holds what a repo setup writes: an `i2c.yaml` with the keys of one repo, `openspec/` with `config.yaml` and `verify.md`, the generated skills, and the build line and the verify line of the guide.
- Its `openspec/` holds no change and no spec, so removing it loses no plan.
- Workspace B's setup on 2026-12-11 wrote a workspace file and no repo files; the questions on OpenSpec that it asked wrote nothing.
- Each of the three already enables the plugin in `.claude/settings.json`.
