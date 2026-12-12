## ADDED Requirements

### Requirement: Setup names the kind of a folder first
Setup SHALL name the kind of the folder before any other question and any write. A folder whose `i2c.yaml` holds the block `workspace` SHALL be a workspace, with no question, except as the next requirement says. A folder that is no git repo and holds child git repos SHALL be a workspace after one question that confirms it. A git repo with child git repos SHALL get one question: workspace or repo. Any other git repo SHALL be a repo, with no question, and any other folder SHALL stop setup.

#### Scenario: A plain folder of repos
- **WHEN** the owner runs setup in a folder that is no git repo and holds three child folders that are git repos
- **THEN** setup asks one question that confirms the kind workspace, and on a yes goes on as a workspace

#### Scenario: A git repo with child repos
- **WHEN** the owner runs setup in a git repo whose two child folders are git repos of their own
- **THEN** setup asks one question, workspace or repo, before any write

#### Scenario: A plain repo
- **WHEN** the owner runs setup in a git repo with no child git repo
- **THEN** setup asks no question on the kind, and goes on as a repo

### Requirement: Setup asks the kind of a repo with a workspace file
A git repo with no child git repo whose `i2c.yaml` holds the block `workspace` SHALL get one question on its kind, workspace or repo, before any write, unless it is a workspace that is set up (the requirement "Setup leaves a workspace that is set up"): then setup SHALL ask no question on its kind. On repo, setup SHALL convert it with the migration program and `--kind repo`: the trial run with `--dry-run`, the whole list to the owner, one yes for the whole list, then the run with `--yes`.

#### Scenario: A repo with a workspace file
- **WHEN** the owner runs setup in a git repo with no child git repo, whose `i2c.yaml` holds the block `workspace`
- **THEN** setup asks one question, workspace or repo, before any write

#### Scenario: A repo set up as a workspace
- **WHEN** the owner answers repo to the question on the kind of a git repo with no child git repo, whose `i2c.yaml` holds the block `workspace`
- **THEN** setup runs the migration program with `--kind repo --dry-run`, shows the whole list and asks one yes, and only after the yes does it run the program with `--yes`

#### Scenario: A repo with a workspace file that is set up
- **WHEN** the owner runs setup again in a git repo with no child git repo, whose `i2c.yaml` holds the block `workspace` and passes the check script at the current version, and whose `AGENTS.md` holds the section `## Workspace`
- **THEN** setup asks no question on the kind, changes no file, and stops

### Requirement: Setup asks three choices in a workspace
In a workspace, setup SHALL ask three choices, one question each: the Plannotator switch, the autonomy, and the OpenSpec store, which offers none and recommends a child folder that is an OpenSpec store when it finds one. It SHALL ask no choice of a repo.

#### Scenario: The questions of a workspace
- **WHEN** the owner runs setup in a workspace
- **THEN** setup asks the three questions, and no question on a gate, a command, a rule or a place of a repo

### Requirement: Setup writes only the files of a workspace
In a workspace, setup SHALL write `i2c.yaml` with `version`, `global` and `workspace`, the two sections of the workspace guide into `AGENTS.md` from the example file of the plugin, the line `@AGENTS.md` into `CLAUDE.md`, and the plugin into `.claude/settings.json`. It SHALL write no block `repo`, no `openspec/` folder, no generated skill, no build line and no verify line.

#### Scenario: A workspace with a store
- **WHEN** the owner sets up a workspace and names the store `platform-enhancements`
- **THEN** `i2c.yaml` holds `workspace.openspec_store: platform-enhancements`, the check script passes on it, and the folder holds no `openspec/`

#### Scenario: The guide of a workspace
- **WHEN** setup has set up a workspace
- **THEN** its `AGENTS.md` holds the section `## Workspace` with a table of the child repos, and a section that says the workspace stores no term and no decision

### Requirement: Setup names the child repos that are not set up
At the end of a setup in a workspace, setup SHALL name each child repo that holds no `i2c.yaml`, with the command to run there.

#### Scenario: A child repo that is not set up
- **WHEN** one child repo of the workspace holds no `i2c.yaml`
- **THEN** the last answer of setup names that repo and `/idea-to-code:setup`

### Requirement: Setup converts a folder of the wrong kind
When setup names a folder a workspace and the folder holds what setup writes only into a repo, setup SHALL run the migration program with `--kind workspace --dry-run`, show the owner the whole list, and run it with `--yes` only after one yes for the whole list. On a refused `openspec/`, setup SHALL ask whether to keep it with `--keep-openspec` or to stop.

#### Scenario: A workspace set up as a repo
- **WHEN** the owner runs setup in a folder that an earlier setup set up as a repo, and setup names it a workspace
- **THEN** setup shows the list of the trial run and asks one yes, and only after the yes are the items gone

#### Scenario: The owner says no
- **WHEN** the owner answers no to the list
- **THEN** no file of the folder changes, and the last answer of setup names the items that stay

### Requirement: Setup leaves a workspace that is set up
In a workspace whose `i2c.yaml` passes the check script at the current version with no `news:` line, and whose `AGENTS.md` holds the section `## Workspace`, setup SHALL change no file, name the child repos with no `i2c.yaml`, and stop.

#### Scenario: A second setup of a workspace
- **WHEN** the owner runs setup again in a workspace that setup has set up at the current version
- **THEN** no file of the folder changes, and the last answer of setup names each child repo with no `i2c.yaml`

### Requirement: Setup leaves a section of the owner in the guide of a workspace
When the `AGENTS.md` of a workspace holds already a section with the heading of a section of `examples/workspace-guide.md`, setup SHALL leave that section as it is, write no second section of that heading, and name the section in its last answer.

#### Scenario: The owner's own section `## Workspace`
- **WHEN** the owner sets up a workspace whose `AGENTS.md` holds a section `## Workspace` of the owner's own
- **THEN** `AGENTS.md` holds that section as it was and no second `## Workspace`, and the last answer of setup names it

### Requirement: Setup recommends the store of the workspace in a repo below
In a repo whose workspace file names `workspace.openspec_store`, the question of setup on the OpenSpec store of the repo SHALL recommend that store. Setup SHALL write the answer into the repo's own file, so that a lone clone knows its store.

#### Scenario: A repo below a workspace with a store
- **WHEN** the owner runs setup in a repo below a workspace file that names the store `platform-enhancements`
- **THEN** the question on the store recommends `platform-enhancements`, and on that answer `i2c.yaml` of the repo holds `repo.openspec_store: platform-enhancements`

## MODIFIED Requirements

### Requirement: Setup writes the current version
Setup SHALL write `version` with the current version as the first line of each `i2c.yaml` that it creates. The conversion of the old places SHALL do the same.

#### Scenario: A fresh repo
- **WHEN** setup writes the first `i2c.yaml` of a repo
- **THEN** the first line of the file is the line of the current version, `version: 4`
