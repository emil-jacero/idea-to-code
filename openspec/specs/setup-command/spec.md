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
- **THEN** `i2c.yaml` holds `rules.pull_request.word_cap: 250`

#### Scenario: The attribution line
- **WHEN** the owner answers that commits carry no attribution line
- **THEN** the `## Text rules` section of the repo guide holds an `Attribution:` point that says so

### Requirement: Setup moves the rules of the old places
In a repo that holds a rule, a command or a gate line in an old place, setup SHALL run the conversion first. It SHALL then show the converted values in one list, and ask the owner one question: keep them all, or go through them one by one. It SHALL ask each choice that holds no value after the conversion.

#### Scenario: A repo set up the old way
- **WHEN** the owner runs setup in a repo whose rules file holds `Word cap: 300`
- **THEN** `i2c.yaml` holds `rules.pull_request.word_cap` with the value 300, and the old line is gone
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
Setup SHALL create no run folder and SHALL write no run event. It SHALL read its input from the text that the person typed after the command, and SHALL NOT depend on a harness filling in a placeholder. In a repo that is set up, setup SHALL show the values that the repo holds, and ask which choice to change.

#### Scenario: Setup runs a second time
- **WHEN** the owner runs setup in a repo whose `i2c.yaml` passes the check script
- **THEN** setup shows the values of the file and asks which choice to change
- **AND** it changes no key that the owner did not name

#### Scenario: Text after the command
- **WHEN** a person types `/idea-to-code:setup plannotator` in either harness
- **THEN** setup goes to the choice of the switch of Plannotator

### Requirement: Setup asks the default autonomy
Setup SHALL ask the default autonomy of the project as one of its questions, with the values `step`, `run` and `chief` and with `step` as the recommended option, and SHALL write the answer as `agents.autonomy`. The question SHALL say that `chief` needs Claude Code and Plannotator. Setup SHALL ask no question on the models of the sizes, and SHALL write no `agents.models` block. In a repo whose `i2c.yaml` passes the check script and holds no `agents` block, setup SHALL not stop for that block.

#### Scenario: The owner takes the default
- **WHEN** the owner answers the question on the autonomy with `step`
- **THEN** `i2c.yaml` holds `agents.autonomy: step` and no `agents.models`

#### Scenario: A repo from before the block
- **WHEN** the owner runs setup in a repo whose `i2c.yaml` passes the check script and holds no `agents` block
- **THEN** setup reports that the file is well formed, as it does today

### Requirement: Setup mends the old keys
In a repo whose `i2c.yaml` holds `parts.review_tool` or `parts.chief_of_staff`, setup SHALL write the new key by a fixed map, remove the old key, ask no question for it, and list each change. `parts.review_tool: plannotator` SHALL become `parts.plannotator: on`, and `none` SHALL become `off`. `parts.chief_of_staff: on` SHALL become `agents.autonomy: chief`, and `parts.chief_of_staff: off` SHALL be removed with no new key.

#### Scenario: An old file is mended
- **WHEN** setup runs in a repo whose `i2c.yaml` holds `parts.review_tool: none` and `parts.chief_of_staff: on`
- **THEN** `i2c.yaml` holds `parts.plannotator: off` and `agents.autonomy: chief`, and neither old key
- **AND** the last answer of setup lists both changes

### Requirement: Setup asks before it mends the workspace file
When the `i2c.yaml` of the folder that holds the main checkout holds `workspace.review_tool`, setup SHALL show the change to `workspace.plannotator` by the same map as the repo file, and SHALL ask the owner for a yes before it writes that file.

#### Scenario: An old key in the workspace file
- **WHEN** setup runs in a repo whose workspace file holds `workspace.review_tool: plannotator`
- **THEN** setup shows the line `workspace.plannotator: on`, and asks for a yes before it changes that file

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
