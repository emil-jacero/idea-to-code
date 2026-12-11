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
- **THEN** the first line of the file is the line of the current version, `version: 2`

### Requirement: Setup asks the places of a repo
Setup SHALL ask each place of a repo as one question: the glossary, the folder of the decision records, the OpenSpec store and the tracker. Each question SHALL offer none as an answer. Setup SHALL write the key of a place that the owner names, and SHALL write no key on the answer none.

#### Scenario: The repo has no store
- **WHEN** the owner answers none to the question on the OpenSpec store
- **THEN** `i2c.yaml` holds no `repo.openspec_store`

#### Scenario: The repo has a glossary
- **WHEN** the owner answers the question on the glossary with `GLOSSARY.md`
- **THEN** `i2c.yaml` holds `repo.glossary: "GLOSSARY.md"`
