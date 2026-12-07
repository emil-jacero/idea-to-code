# project-config Specification

## Purpose

Defines the config file of a project: the one committed file that holds the settings of the flow in a repo, how the skills read it, what checks it, and what happens in a repo that does not hold it yet.

## Requirements

### Requirement: One config file per repo
A repo that runs the flow SHALL hold one config file, `i2c.yaml`, at the root of the repo, and a commit SHALL carry it. The file SHALL hold the choices of the project, the same for every person and agent, and no choice of one person. Its top-level keys SHALL be the blocks `parts`, `gates`, `commands`, `rules` and `workspace`, and no other key.

#### Scenario: A fresh clone
- **WHEN** a person clones a repo that is set up, outside any workspace
- **THEN** `i2c.yaml` at the root of the clone holds the switches, the gates, the commands and the six rules sections of the project
- **AND** a step command runs there with no other file of the flow than the repo guide and the OpenSpec config

#### Scenario: A sixth block
- **WHEN** `i2c.yaml` holds a top-level key that is none of the five blocks
- **THEN** the check script fails and names the key

### Requirement: Six rules sections stand in the config file
The skills SHALL read the commit rules, the release rules, the pull request rules, the merge rule, the rules on decision records and the written standards from the `rules` block of `i2c.yaml`. No skill SHALL read one of these six sections from the repo guide or from a rules file. The `## Text rules` section SHALL stay in the repo guide, and the skills SHALL read it there.

#### Scenario: The commit skill reads its rules
- **WHEN** the `idea-to-code:commit` skill writes a commit message in a repo whose `i2c.yaml` holds `rules.commit.subject`
- **THEN** the message follows that value
- **AND** the `Project rules:` line of the skill names `i2c.yaml`

#### Scenario: Text rules stay in the repo guide
- **WHEN** the repo guide holds a `## Text rules` section with an `Attribution:` point
- **THEN** the commit skill and the pull request skill follow that point
- **AND** the check script fails on an `i2c.yaml` that holds a `rules.text` key

### Requirement: The form of a rule in the file
A labelled rule SHALL be a key of its section under `rules`, with its value in the words of the project. A rule in free words SHALL be an item of the list `added` of its section. A pointer line SHALL be an item of the list `read` of its section, with a `file` inside the repo and the task `before` which the skill reads it. A section of the project's own SHALL stand under `rules.own`, and the check script SHALL accept any key there.

#### Scenario: An added rule
- **WHEN** `rules.pull_request.added` holds one rule in free words
- **THEN** the pull request skill follows it as written
- **AND** the check script passes

#### Scenario: A section of the project's own
- **WHEN** `rules.own` holds a section that the plugin does not know
- **THEN** the check script passes
- **AND** no skill of the plugin reads that section unless a rule of the project points at it

### Requirement: The commands and the gates stand in the config file
The `commands` block SHALL hold the check command, the test command, the test-file patterns and the two check scripts of the repo, under the keys `check`, `test`, `test_files`, `slice_check` and `test_check`. The `gates` block SHALL hold the keys `plan` and `result`, each `on` or `off`. The skills SHALL read them there. No skill SHALL read a command or a gate line from the `context:` block of `openspec/config.yaml` or from the repo guide.

#### Scenario: Verify runs the test command
- **WHEN** verify runs in a repo whose `i2c.yaml` holds `commands.test`
- **THEN** verify runs that command once

#### Scenario: A gate is off
- **WHEN** `gates.plan` is `off` and propose has written a change folder
- **THEN** the plan gate has the outcome `off`
- **AND** its record names the config file as the source

### Requirement: Each optional part has a switch
The `parts` block SHALL hold one switch, `on` or `off`, for each of these optional parts: the enhancement store, tracker issues, many repos in one workspace, releases from commit types, specs, side steps, the glossary with decision records, check scripts, and the chief of staff. The two keys of the `gates` block SHALL be the switch of the owner gates. The `parts` block with each of its keys and the `gates` block with both of its keys SHALL be required.

#### Scenario: A switch is missing
- **WHEN** `i2c.yaml` holds no `parts.side_steps`
- **THEN** the check script fails and names the key

#### Scenario: The switch of the chief of staff is missing
- **WHEN** `i2c.yaml` holds every other key of the `parts` block and no `parts.chief_of_staff`
- **THEN** the check script fails and names `parts.chief_of_staff`

#### Scenario: The switch of the chief of staff has a value
- **WHEN** `i2c.yaml` holds `parts.chief_of_staff: on`, or `parts.chief_of_staff: off`
- **THEN** the check script passes

#### Scenario: Setup mends a file from before the switch
- **WHEN** setup runs in a repo whose `i2c.yaml` holds no `parts.chief_of_staff`
- **THEN** setup asks the owner for that one switch and writes it
- **AND** the check script passes after the write

### Requirement: A switch that is off wins
A skill SHALL read the switch of a part before any other key of that part. A part that is off SHALL behave as that part does in a repo that does not have it. The check script SHALL report each key of a part that is off, and SHALL NOT fail for it.

#### Scenario: A switch disagrees with a value
- **WHEN** `parts.check_scripts` is `off` and `commands.slice_check` holds a command
- **THEN** no skill runs that command
- **AND** the check script reports the key and passes

#### Scenario: The enhancement store is off
- **WHEN** `parts.enhancement_store` is `off` and explore reaches its track question
- **THEN** explore asks no track question for a store

### Requirement: The review tool is a setting
`parts.review_tool` SHALL hold `plannotator` or `none`. With `plannotator`, the owner gate SHALL show the work in that tool. With `none`, the owner gate SHALL show its summary and ask one question, also in a session that has the tool. When the value is `plannotator` and the session does not have the tool, the owner gate SHALL show its summary with one question, and SHALL say that the tool is missing.

#### Scenario: The project says none
- **WHEN** `parts.review_tool` is `none` and the session has Plannotator
- **THEN** the owner gate shows its summary and asks one question

#### Scenario: The tool is missing
- **WHEN** `parts.review_tool` is `plannotator` and the session does not have Plannotator
- **THEN** the owner gate shows its summary and asks one question
- **AND** it says that the review tool of the project is missing in this session

### Requirement: An absent key keeps its default
A key of the `commands` block or of the `rules` block that `i2c.yaml` does not state SHALL keep the default of the skill that reads it.

#### Scenario: No word cap in the file
- **WHEN** `i2c.yaml` holds no `rules.pull_request.word_cap`
- **THEN** the pull request skill uses its default of 250 words

### Requirement: A check script checks the config file
The plugin SHALL hold a check script that a skill runs as a command on a repo. The script SHALL fail and name the key when the file holds an unknown key, a value of the wrong kind or no value for a required key. It SHALL need only `python3` and a YAML parser. Setup SHALL run it after each write of the file. Each of the four step commands SHALL run it before its first other write, and SHALL stop when it fails.

#### Scenario: A key with a typing error
- **WHEN** `i2c.yaml` holds `rules.pull_request.wordcap`
- **THEN** the check script fails and names that key

#### Scenario: A wrong kind of value
- **WHEN** `gates.plan` holds `maybe`
- **THEN** the check script fails and names the key and the values that it accepts

#### Scenario: A step command meets a broken file
- **WHEN** a step command starts in a repo whose `i2c.yaml` fails the check script
- **THEN** the step command writes nothing else and shows the messages of the script

### Requirement: A step command needs the config file
Explore, propose, build and verify SHALL stop in a repo that holds no `i2c.yaml` and no rule in an old place. The stop SHALL name `/idea-to-code:setup`, and SHALL come before any other write. A method skill that runs outside the four step commands SHALL go on with its defaults in such a repo.

#### Scenario: Explore in a repo with no config file
- **WHEN** a person starts explore in a repo that holds no `i2c.yaml` and no rule in an old place
- **THEN** explore writes no run folder and names `/idea-to-code:setup`

#### Scenario: A method skill runs alone
- **WHEN** a person asks for a commit in a repo that holds no `i2c.yaml`, outside the four step commands
- **THEN** the commit skill writes the commit with its defaults

### Requirement: Explore, propose and setup convert the old places
An old place is a rules section of the six in the repo guide or in a rules file, the `Rules file:` line, or a command line or a gate line outside `i2c.yaml`. Explore, propose and setup SHALL convert a repo that holds one: they SHALL move each old value into `i2c.yaml` in its own words, remove the old line, make no commit, and tell the owner each file that changed.

#### Scenario: Explore finds a rules file
- **WHEN** explore starts in a repo whose rules file holds `## Commit rules` and whose repo guide holds a `Rules file:` line
- **THEN** `i2c.yaml` holds those rules under `rules.commit`, and the heading and the `Rules file:` line are gone
- **AND** explore names each file that changed and makes no commit

### Requirement: Build, verify and a method skill alone stop at an old place
Build, verify and a method skill that reads a rule (commit, pull request, code review, domain modeling) and runs outside the four step commands SHALL NOT convert. In a repo that holds an old place, each SHALL stop before any write and name `/idea-to-code:setup`.

#### Scenario: Build finds old places
- **WHEN** build starts in a repo whose OpenSpec config still holds a `Tests:` line in its `context:` block
- **THEN** build writes nothing and names `/idea-to-code:setup`

### Requirement: A key in both places is put to the owner
When a key stands in `i2c.yaml` and in an old place with another value, the conversion SHALL put one question to the owner, and SHALL change neither value before the answer.

#### Scenario: A key stands in both places
- **WHEN** `i2c.yaml` holds `rules.pull_request.word_cap: 250` and an old section holds `Word cap: 300`
- **THEN** the conversion asks the owner one question, and changes neither value before the answer

### Requirement: A workspace may override the review tool
The owner gate SHALL read the block `workspace` of the `i2c.yaml` in the folder that holds the main checkout of the repo, when that file exists, and no other key of that file. The block SHALL hold only the key `review_tool`. Its value SHALL win over `parts.review_tool` of the repo. The check script SHALL fail on any other key in the block. The owner gate SHALL name the file that its review tool came from. A repo SHALL run with no such file.

#### Scenario: The workspace wins
- **WHEN** the `i2c.yaml` of a repo holds `parts.review_tool: none` and the `i2c.yaml` one folder above holds `workspace.review_tool: plannotator`
- **THEN** the owner gate shows the work in Plannotator, and names the file of the workspace as the source

#### Scenario: Another key in the block
- **WHEN** a `workspace` block holds a `gates` key
- **THEN** the check script fails and names the key

#### Scenario: A lone clone
- **WHEN** the folder above the repo holds no `i2c.yaml`
- **THEN** the owner gate uses `parts.review_tool` of the repo
