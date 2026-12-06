# setup-command Specification

## Purpose

Defines the command that sets up a repo for the flow: what it runs, what it asks the owner, what it writes, and what it leaves to the owner.

## Requirements

### Requirement: A setup command sets up a repo
The plugin SHALL ship the command `/idea-to-code:setup`. In a repo that is not set up, it SHALL run each step of the setup that an agent can run: the OpenSpec folder with its generated skills, the OpenSpec config, the build line of the repo guide, the repo guide that the harness loads, and the name of the plugin in the settings of a harness that has such a file. It SHALL then ask the choices of the project and write `i2c.yaml` and the `## Text rules` section of the repo guide.

#### Scenario: A fresh repo
- **WHEN** the owner runs `/idea-to-code:setup` in a git repo that holds no `openspec/` folder, and answers its questions
- **THEN** the check script passes on the `i2c.yaml` of the repo
- **AND** `/idea-to-code:explore` starts a run in that repo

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
- **WHEN** a person types `/idea-to-code:setup review tool` in either harness
- **THEN** setup goes to the choice of the review tool
