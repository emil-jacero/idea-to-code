# setup-command Specification

## Purpose

Defines the command that sets up a repo for the flow: what it runs, what it asks the owner, what it writes, and what it leaves to the owner.

## Requirements

### Requirement: A setup command sets up a repo
The plugin SHALL ship the command `/idea-to-code:setup`. In a repo that is not set up, it SHALL run each step of the setup that an agent can run: the OpenSpec folder with its generated skills, the OpenSpec config, the build line of the repo guide, the repo guide that the harness loads, and the name of the plugin in the settings of a harness that has such a file. It SHALL then ask the choices of the project and write `i2c.yaml` and the `## Text rules` section of the repo guide.

#### Scenario: A fresh repo
- **WHEN** the owner runs `/idea-to-code:setup` in a git repo that holds no `openspec/` folder, and answers its questions
- **THEN** the check script passes on the `i2c.yaml` of the repo
- **AND** `/idea-to-code:idea` starts a run in that repo

### Requirement: Setup asks each choice and writes the answer
Setup SHALL put each choice of the project to the owner as one question per message, in the form of the `idea-to-code:grilling` skill, with the default of the skills as the recommended option. It SHALL write each key that it asked about, also when the answer equals the default. It SHALL run the check script after each write of `i2c.yaml`.

#### Scenario: An answer equals the default
- **WHEN** the owner answers the question on the word cap of a pull request body with the default
- **THEN** `i2c.yaml` holds `repo.rules.pull_request.word_cap: 250`

#### Scenario: The attribution line
- **WHEN** the owner answers that commits carry no attribution line
- **THEN** the `## Text rules` section of the repo guide holds an `Attribution:` point that says so

### Requirement: Setup moves the rules of the old places
In a repo that holds a rule, a command or a gate line in an old place, setup SHALL run the conversion first. It SHALL then show the converted values in one list, and ask the owner one question: keep them all, or go through them one by one. It SHALL ask each choice that holds no value after the conversion.

#### Scenario: A repo set up the old way
- **WHEN** the owner runs setup in a repo whose rules file holds `Word cap: 300`
- **THEN** `i2c.yaml` holds `repo.rules.pull_request.word_cap` with the value 300, and the old line is gone
- **AND** setup shows that value in its list of converted values

### Requirement: Setup asks before it changes the machine
Before a step that changes the machine and not only the repo, such as a line that changes the global OpenSpec config or a global install, setup SHALL ask the owner for a yes. On a no, it SHALL name the lines for the owner to run, and stop.

#### Scenario: The global OpenSpec config
- **WHEN** the setup of a repo needs the two lines that change the global OpenSpec config
- **THEN** setup shows the two lines and asks for a yes before it runs them

### Requirement: Setup commits nothing
Setup SHALL make no commit. At its end it SHALL list each file that it wrote or changed.

#### Scenario: The end of setup
- **WHEN** setup has written its last file
- **THEN** `git log` holds no new commit
- **AND** the last answer of setup lists each changed file

### Requirement: Setup is no step of a run
Setup SHALL create no run folder and SHALL write no run event. It SHALL read its input from the text that the person typed after the command, and SHALL NOT depend on a harness filling in a placeholder. In a repo that is set up and current, setup with no input SHALL show the values that the repo holds, SHALL say that the repo is current, and SHALL name how to change one choice. It SHALL ask no question there.

#### Scenario: Setup runs a second time
- **WHEN** the owner runs setup with no input in a repo whose `i2c.yaml` passes the check script at the current version
- **THEN** setup shows the values of the file, says that the repo is current, and names how to change one choice
- **AND** it changes no key and asks no question

#### Scenario: Text after the command
- **WHEN** a person types `/idea-to-code:setup plannotator` in either harness
- **THEN** setup goes to the choice of the switch of Plannotator

### Requirement: Setup asks the default autonomy
Setup SHALL ask the default autonomy of the project as one of its questions, with the values `step`, `run` and `chief` and with `step` as the recommended option, and SHALL write the answer as `global.autonomy`. The question SHALL say that `chief` needs Claude Code and Plannotator. Setup SHALL ask no question on the models of the sizes, and SHALL write no `global.models` block. In a repo whose `i2c.yaml` passes the check script and holds no `global.autonomy`, setup SHALL not stop for that key.

#### Scenario: The owner takes the default
- **WHEN** the owner answers the question on the autonomy with `step`
- **THEN** `i2c.yaml` holds `global.autonomy: step` and no `global.models`

#### Scenario: A repo from before the block
- **WHEN** the owner runs setup in a repo whose `i2c.yaml` passes the check script and holds no `global.autonomy`
- **THEN** setup reports that the file is well formed, and asks no question on the autonomy

### Requirement: Setup deletes the OpenSpec skills the flow never loads
After `openspec init` or `openspec update`, setup SHALL delete, in `.agents/skills/` and `.claude/skills/` of the repo, the seven generated OpenSpec skills that the flow never loads: apply-change, ff-change, onboard, bulk-archive-change, new-change, continue-change and update-change, each with the prefix `openspec-`. It SHALL keep the other five. It SHALL list each deleted folder at its end, and commit nothing.

#### Scenario: A fresh repo
- **WHEN** the owner runs setup in a repo with no `openspec/` folder, and answers its questions
- **THEN** the OpenSpec skill folders of the repo are exactly the five kept skills
- **AND** the repo guide holds the guard line of the build
- **AND** `git log` holds no new commit

### Requirement: The delete leaves other repos and the guard line
Setup SHALL NOT change the workflow list of the global OpenSpec config to delete a skill, and SHALL keep the guard line of the build in the repo guide as the backup.

#### Scenario: Other repos stay as they are
- **WHEN** setup has run in one repo
- **THEN** the workflow list of the global OpenSpec config is the one it was before setup, apart from the two profile lines that setup asks for

### Requirement: Setup migrates a repo that is behind
In a repo whose `i2c.yaml` is from before the version or behind the current one, setup SHALL run the migration program, and SHALL read the sections of the migration guide for the versions in between. It SHALL ask the owner each value that the program needs and each question that those sections name, and SHALL run the program again with the answers. It SHALL ask no question for a key that only moves. At its end it SHALL list each change of the migration.

#### Scenario: An old file is migrated
- **WHEN** setup runs in a repo whose `i2c.yaml` holds `parts.review_tool: none` and `parts.chief_of_staff: on`
- **THEN** `i2c.yaml` holds `global.plannotator: off` and `global.autonomy: chief`, and neither old key
- **AND** setup asked no question for these keys, and its last answer lists both changes

#### Scenario: A value that only the owner knows
- **WHEN** setup runs in a repo whose old file holds `parts.enhancement_store: on`
- **THEN** setup asks the owner one question for the id of the store, and `i2c.yaml` then holds `repo.openspec_store` with the answer

#### Scenario: A comment of the owner
- **WHEN** the migration program prints a comment of the old file that stood at a key
- **THEN** setup puts the comment back at the new key, or names it in its last answer when the key is gone

### Requirement: Setup asks before it migrates the workspace file
When the workspace file is from before the version or behind the current one, setup SHALL show the moves that the migration program would make in it, and SHALL ask the owner for a yes before the program writes that file. On a no, setup SHALL leave the file as it is, and SHALL name it at its end.

#### Scenario: An old workspace file
- **WHEN** setup runs in a repo whose workspace file holds `workspace.plannotator: on` and no `version`
- **THEN** setup shows the line `global.plannotator: on`, and asks for a yes before it changes that file

#### Scenario: The owner says no
- **WHEN** the owner answers no to the migration of the workspace file
- **THEN** the workspace file holds the same bytes as before, and the last answer of setup names it

### Requirement: Setup can run again at any time
A run of setup in a repo that is set up SHALL bring the repo to what the installed plugin expects: it SHALL run each step of the setup that is missing, and SHALL migrate a file that is behind. A run right after it SHALL change no file and SHALL ask no question.

#### Scenario: A run after a plugin update
- **WHEN** the owner runs setup in a repo whose file is behind the current version
- **THEN** the check script passes on `i2c.yaml` at the current version, and the last answer of setup lists each change

#### Scenario: A second run right after the first
- **WHEN** the owner runs setup again in that repo, with no input
- **THEN** no file of the repo changes, and setup asks no question

### Requirement: Setup writes the current version
Setup SHALL write `version` with the current version as the first line of each `i2c.yaml` that it creates. The conversion of the old places SHALL do the same.

#### Scenario: A fresh repo
- **WHEN** setup writes the first `i2c.yaml` of a repo
- **THEN** the first line of the file is the line of the current version, `version: 8`

### Requirement: Setup asks the places of a repo
Setup SHALL ask each place of a repo as one question: the glossary, the folder of the decision records, the OpenSpec store and the tracker. Each question SHALL offer none as an answer. Setup SHALL write the key of a place that the owner names, and SHALL write no key on the answer none.

#### Scenario: The repo has no store
- **WHEN** the owner answers none to the question on the OpenSpec store
- **THEN** `i2c.yaml` holds no `repo.openspec_store`

#### Scenario: The repo has a glossary
- **WHEN** the owner answers the question on the glossary with `GLOSSARY.md`
- **THEN** `i2c.yaml` holds `repo.glossary: "GLOSSARY.md"`

### Requirement: Setup names the kind of a folder first
Setup SHALL name the kind of the folder before any other question and any write. A folder whose `i2c.yaml` holds the block `workspace` SHALL be a workspace, with no question, except as the next requirement says. A folder that is no git repo and holds child git repos SHALL be a workspace after one question that confirms it. A git repo with child git repos SHALL get one question: workspace or repo. Any other git repo SHALL be a repo, with no question, and any other folder SHALL stop setup.

#### Scenario: A plain folder of repos
- **WHEN** the owner runs setup in a folder that is no git repo, holds three child folders that are git repos, and holds no `i2c.yaml` with the block `workspace`
- **THEN** setup asks one question that confirms the kind workspace, and on a yes goes on as a workspace

#### Scenario: A git repo with child repos
- **WHEN** the owner runs setup in a git repo whose two child folders are git repos of their own, and whose `i2c.yaml`, if any, holds no block `workspace`
- **THEN** setup asks one question, workspace or repo, before any write

#### Scenario: A plain repo
- **WHEN** the owner runs setup in a git repo with no child git repo, whose `i2c.yaml`, if any, holds no block `workspace`
- **THEN** setup asks no question on the kind, and goes on as a repo

### Requirement: Setup asks the kind of a repo with a workspace file
A git repo with no child git repo whose `i2c.yaml` holds the block `workspace` SHALL get one question on its kind, workspace or repo, before any write, also when it is set up. On repo, setup SHALL convert it with the migration program and `--kind repo`: the trial run with `--dry-run`, the whole list to the owner, one yes for the whole list, then the run with `--yes`.

#### Scenario: A repo with a workspace file
- **WHEN** the owner runs setup in a git repo with no child git repo, whose `i2c.yaml` holds the block `workspace`, set up or not
- **THEN** setup asks one question, workspace or repo, before any write

#### Scenario: A repo set up as a workspace
- **WHEN** the owner answers repo to the question on the kind of a git repo with no child git repo, whose `i2c.yaml` holds the block `workspace`
- **THEN** setup runs the migration program with `--kind repo --dry-run`, shows the whole list and asks one yes, and only after the yes does it run the program with `--yes`

### Requirement: Setup asks four choices in a workspace
In a workspace, setup SHALL ask four choices, one question each: the Plannotator switch, the autonomy, the OpenSpec store, which offers none and recommends a child folder that is an OpenSpec store when it finds one, and the tracker, the repo of its issues on the git host, which offers none and recommends the place that the `repo.tracker` of the child repos names when they all name one place. The answer none SHALL write no key. It SHALL ask no choice of a repo.

#### Scenario: The questions of a workspace
- **WHEN** the owner runs setup in a workspace
- **THEN** setup asks the four questions, and no question on a gate, a command, a rule or a place of a repo

#### Scenario: A workspace with a tracker
- **WHEN** the owner sets up a workspace and names the tracker `example-org/.github`
- **THEN** `i2c.yaml` holds `workspace.tracker` with `kind: issues` and `place: example-org/.github`, and the check script passes on it

#### Scenario: The child repos name one tracker
- **WHEN** the owner sets up a workspace whose two child repos each hold `repo.tracker.place: example-org/.github`
- **THEN** the question on the tracker recommends `example-org/.github`

#### Scenario: No tracker
- **WHEN** the owner answers none to the question on the tracker
- **THEN** `i2c.yaml` of the workspace holds no `workspace.tracker`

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

### Requirement: Setup recommends the tracker of the workspace in a repo below
In a repo whose workspace file names `workspace.tracker`, the question of setup on the tracker of the repo SHALL recommend the place of that tracker. Setup SHALL write the answer into the repo's own file, as `repo.tracker` with `kind: issues`, so that a lone clone knows its tracker.

#### Scenario: A repo below a workspace with a tracker
- **WHEN** the owner runs setup in a repo below a workspace file whose `workspace.tracker.place` is `example-org/.github`
- **THEN** the question on the tracker recommends `example-org/.github`, and on that answer `i2c.yaml` of the repo holds `repo.tracker` with `kind: issues` and `place: example-org/.github`

### Requirement: Setup asks the three commands of verify
In a fresh repo, setup SHALL ask three questions after its questions on the other commands: one for each of `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples`. Each SHALL offer none, which writes no key, and SHALL recommend a command that the repo shows in a task file, a make file or a package file. Setup SHALL install no tool and SHALL ask nothing for `repo.verify.full_pass_at`.

#### Scenario: A repo that shows a coverage script
- **WHEN** the owner runs setup in a fresh repo whose package file holds a script `coverage`
- **THEN** the question on `repo.commands.coverage` recommends that script, and on that answer `i2c.yaml` holds `repo.commands.coverage` with the command of the script

#### Scenario: No tool for planted bugs
- **WHEN** the owner answers none to the question on `repo.commands.planted_bugs`
- **THEN** `i2c.yaml` holds no `repo.commands.planted_bugs`, and setup installs no tool

#### Scenario: A repo that shows no command
- **WHEN** the owner runs setup in a fresh repo with no task file, no make file and no package file
- **THEN** each of the three questions offers none, and recommends no command

#### Scenario: A repo migrated from version 6
- **WHEN** setup migrates a repo whose `i2c.yaml` is of version 6
- **THEN** setup asks the three questions, one for each of the three commands, with none as an answer
- **AND** it asks no question for `repo.verify.full_pass_at`

### Requirement: The template of the verify rules holds only the rules of a repo
The template of the verify rules, `examples/verify.md`, which setup copies to `openspec/verify.md`, SHALL hold no check that verify runs with a reader of its own: no check of the code review and no check for unasked work.

#### Scenario: A fresh repo's verify rules
- **WHEN** setup copies the verify rules into a repo
- **THEN** `openspec/verify.md` holds no check of the code review and no check for unasked work, and keeps the other parts of the template
