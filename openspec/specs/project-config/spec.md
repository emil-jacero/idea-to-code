# project-config Specification

## Purpose

Defines the config file of a project: the one committed file that holds the settings of the flow in a repo, how the skills read it, what checks it, and what happens in a repo that does not hold it yet.

## Requirements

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
- **WHEN** `gates.plan` is `off` and the write stage of the Idea phase has written a change folder
- **THEN** the plan gate has the outcome `off`
- **AND** its record names the config file as the source

### Requirement: A switch that is off wins
A skill SHALL read the switch of a part before any other key of that part. A part that is off SHALL behave as that part does in a repo that does not have it. The check script SHALL report each key of a part that is off, and SHALL NOT fail for it.

#### Scenario: A switch disagrees with a value
- **WHEN** `parts.check_scripts` is `off` and `commands.slice_check` holds a command
- **THEN** no skill runs that command
- **AND** the check script reports the key and passes

#### Scenario: The enhancement store is off
- **WHEN** `parts.enhancement_store` is `off` and the grill of the Idea phase reaches its track question
- **THEN** the grill asks no track question for a store

### Requirement: An absent key keeps its default
A key of the `commands` block, of the `rules` block or of the `agents` block that `i2c.yaml` does not state SHALL keep the default of the skill that reads it.

#### Scenario: No word cap in the file
- **WHEN** `i2c.yaml` holds no `rules.pull_request.word_cap`
- **THEN** the pull request skill uses its default of 250 words

#### Scenario: No model for a size
- **WHEN** `i2c.yaml` holds `agents.models.large` and no `agents.models.medium`
- **THEN** a medium sub-agent runs on the default model of the table

### Requirement: A check script checks the config file
The plugin SHALL hold a check script that a skill runs as a command on a repo. The script SHALL fail and name the key when the file holds an unknown key, a value of the wrong kind or no value for a required key. It SHALL need only `python3` and a YAML parser. Setup SHALL run it after each write of the file. Each of the three step commands SHALL run it before its first other write, and SHALL stop when it fails.

#### Scenario: A key with a typing error
- **WHEN** `i2c.yaml` holds `rules.pull_request.wordcap`
- **THEN** the check script fails and names that key

#### Scenario: A wrong kind of value
- **WHEN** `gates.plan` holds `maybe`
- **THEN** the check script fails and names the key and the values that it accepts

#### Scenario: A step command meets a broken file
- **WHEN** a step command starts in a repo whose `i2c.yaml` fails the check script
- **THEN** the step command writes nothing else and shows the messages of the script

### Requirement: Build, verify and a method skill alone stop at an old place
Build, verify and a method skill that reads a rule (commit, pull request, code review, domain modeling) and runs outside the three step commands SHALL NOT convert. In a repo that holds an old place, each SHALL stop before any write and name `/idea-to-code:setup`.

#### Scenario: Build finds old places
- **WHEN** build starts in a repo whose OpenSpec config still holds a `Tests:` line in its `context:` block
- **THEN** build writes nothing and names `/idea-to-code:setup`

### Requirement: A key in both places is put to the owner
When a key stands in `i2c.yaml` and in an old place with another value, the conversion SHALL put one question to the owner, and SHALL change neither value before the answer.

#### Scenario: A key stands in both places
- **WHEN** `i2c.yaml` holds `rules.pull_request.word_cap: 250` and an old section holds `Word cap: 300`
- **THEN** the conversion asks the owner one question, and changes neither value before the answer

### Requirement: One config file with six blocks
A repo that runs the flow SHALL hold one config file, `i2c.yaml`, at the root of the repo, and a commit SHALL carry it. The file SHALL hold the choices of the project, the same for every person and agent, and no choice of one person. Its top-level keys SHALL be the blocks `parts`, `gates`, `commands`, `rules`, `workspace` and `agents`, and no other key.

#### Scenario: A fresh clone
- **WHEN** a person clones a repo that is set up, outside any workspace
- **THEN** `i2c.yaml` at the root of the clone holds the switches, the gates, the commands and the six rules sections of the project
- **AND** a step command runs there with no other file of the flow than the repo guide and the OpenSpec config

#### Scenario: A block that the file does not know
- **WHEN** `i2c.yaml` holds a top-level key that is none of the six blocks
- **THEN** the check script fails and names the key

### Requirement: The parts block holds one switch per optional part
The `parts` block SHALL hold one switch, `on` or `off`, for each of these optional parts: the enhancement store, tracker issues, many repos in one workspace, releases from commit types, specs, side steps, the glossary with decision records, check scripts, and Plannotator. The two keys of the `gates` block SHALL be the switch of the owner gates. The `parts` block with each of these keys and the `gates` block with both of its keys SHALL be required.

#### Scenario: A switch is missing
- **WHEN** `i2c.yaml` holds no `parts.side_steps`
- **THEN** the check script fails and names the key

#### Scenario: The switch of Plannotator is missing
- **WHEN** `i2c.yaml` holds every other key of the `parts` block and no `parts.plannotator`
- **THEN** the check script fails and names `parts.plannotator`

### Requirement: The old keys are refused
The check script SHALL fail on `parts.review_tool` and name `parts.plannotator`, on `parts.chief_of_staff` and name `agents.autonomy`, and on `workspace.review_tool` and name `workspace.plannotator`. Each such finding SHALL name `/idea-to-code:setup`, which mends the file.

#### Scenario: An old key of the parts block
- **WHEN** `i2c.yaml` holds `parts.review_tool: plannotator` and `parts.chief_of_staff: on`
- **THEN** the check script fails, names `parts.plannotator` for the first key and `agents.autonomy` for the second, and names `/idea-to-code:setup`

#### Scenario: An old key of the workspace block
- **WHEN** a `workspace` block holds `review_tool: plannotator`
- **THEN** the check script fails, names the file of the workspace and names `workspace.plannotator`

#### Scenario: Setup mends a file from before the change
- **WHEN** setup runs in a repo whose `i2c.yaml` holds `parts.review_tool` and no `parts.plannotator`
- **THEN** setup writes `parts.plannotator` and removes `parts.review_tool`
- **AND** the check script passes after the write

### Requirement: Plannotator is one switch
`parts.plannotator` SHALL be `on` or `off`. With `on`, the questions, gates and reports of a run SHALL go to the Plannotator Inbox. With `off`, they SHALL go to the chat. No other value SHALL name a review tool.

#### Scenario: Plannotator is no tool name
- **WHEN** `i2c.yaml` holds `parts.plannotator: none`
- **THEN** the check script fails, and names the key and the values `on` and `off`

### Requirement: A workspace may override the switch of Plannotator
A session SHALL read the block `workspace` of the `i2c.yaml` in the folder that holds the main checkout of the repo, when that file exists, and no other key of that file. The block SHALL hold only the key `plannotator`, `on` or `off`. Its value SHALL win over `parts.plannotator` of the repo. The check script SHALL fail on any other key in the block. The session SHALL name the file that the switch came from. A repo SHALL run with no such file.

#### Scenario: The workspace wins
- **WHEN** the `i2c.yaml` of a repo holds `parts.plannotator: off` and the `i2c.yaml` one folder above holds `workspace.plannotator: on`
- **THEN** the questions and gates of a run go to the Inbox, and the session names the file of the workspace as the source

#### Scenario: Another key in the block
- **WHEN** a `workspace` block holds a `gates` key
- **THEN** the check script fails and names the key

#### Scenario: A lone clone
- **WHEN** the folder above the repo holds no `i2c.yaml`
- **THEN** the session uses `parts.plannotator` of the repo

### Requirement: The agents block is optional
The `agents` block SHALL hold only the key `autonomy` and the block `models`. `agents.autonomy` SHALL be `step`, `run` or `chief`. The `models` block SHALL hold only the keys `small`, `medium` and `large`, each the name of a model as text. The block and each of its keys SHALL be optional. The check script SHALL pass on a file with no `agents` block, and SHALL fail and name the key on any other key in the block and on a value that a key does not accept.

#### Scenario: No agents block
- **WHEN** `i2c.yaml` holds no `agents` block
- **THEN** the check script passes
- **AND** each run of the repo has the autonomy `step` unless its run file names another

#### Scenario: The project sets a default autonomy
- **WHEN** `i2c.yaml` holds `agents.autonomy: run`
- **THEN** the check script passes

#### Scenario: A value that is no autonomy
- **WHEN** `i2c.yaml` holds `agents.autonomy: gate`
- **THEN** the check script fails, and names the key and the three values that it accepts

#### Scenario: One model and no autonomy
- **WHEN** `i2c.yaml` holds `agents.models.large` and no other key of the block
- **THEN** the check script passes

#### Scenario: An unknown size
- **WHEN** `i2c.yaml` holds `agents.models.huge`
- **THEN** the check script fails and names the key

### Requirement: Chief with Plannotator off is reported
With `parts.plannotator: off`, the check script SHALL report `agents.autonomy: chief` as acting as `run`, and SHALL NOT fail for it.

#### Scenario: Chief with Plannotator off
- **WHEN** `i2c.yaml` holds `agents.autonomy: chief` and `parts.plannotator: off`
- **THEN** the check script passes, and reports that `chief` acts as `run` while Plannotator is off

### Requirement: The switch of the compaction hooks is optional
The `parts` block SHALL accept one more switch, `compaction_hooks`, `on` or `off`, for the compaction hooks. This key SHALL NOT be required: the check script SHALL pass on a file without it, and an absent key SHALL mean `on`.

#### Scenario: The switch of the compaction hooks is absent
- **WHEN** `i2c.yaml` holds each required key of the `parts` block and no `parts.compaction_hooks`
- **THEN** the check script passes

#### Scenario: The switch of the compaction hooks is stated
- **WHEN** `i2c.yaml` holds `parts.compaction_hooks: off`
- **THEN** the check script passes

#### Scenario: The switch of the compaction hooks holds another value
- **WHEN** `i2c.yaml` holds `parts.compaction_hooks: sometimes`
- **THEN** the check script fails and names `parts.compaction_hooks`

### Requirement: Idea and setup convert the old places
An old place is a rules section of the six in the repo guide or in a rules file, the `Rules file:` line, or a command line or a gate line outside `i2c.yaml`. Idea and setup SHALL convert a repo that holds one: they SHALL move each old value into `i2c.yaml` in its own words, remove the old line, make no commit, and tell the owner each file that changed.

#### Scenario: Idea finds a rules file
- **WHEN** the Idea phase starts in a repo whose rules file holds `## Commit rules` and whose repo guide holds a `Rules file:` line
- **THEN** `i2c.yaml` holds those rules under `rules.commit`, and the heading and the `Rules file:` line are gone
- **AND** the Idea phase names each file that changed and makes no commit

### Requirement: Idea, build and verify need the config file
Idea, build and verify SHALL stop in a repo that holds no `i2c.yaml` and no rule in an old place. The stop SHALL name `/idea-to-code:setup`, and SHALL come before any other write. A method skill that runs outside the three step commands SHALL go on with its defaults in such a repo.

#### Scenario: Idea in a repo with no config file
- **WHEN** a person starts the Idea phase in a repo that holds no `i2c.yaml` and no rule in an old place
- **THEN** the Idea phase writes no run folder and names `/idea-to-code:setup`

#### Scenario: A method skill runs alone
- **WHEN** a person asks for a commit in a repo that holds no `i2c.yaml`, outside the three step commands
- **THEN** the commit skill writes the commit with its defaults

### Requirement: The check script warns of an unused OpenSpec skill
When the repo holds the folder of one of the seven OpenSpec skills that setup deletes, the check script SHALL print a warning that names each such folder and `/idea-to-code:setup`, and SHALL still exit 0 when the config file passes.

#### Scenario: An update brought apply back
- **WHEN** `.claude/skills/openspec-apply-change` exists and `i2c.yaml` is valid
- **THEN** the check script prints a warning that names that folder and `/idea-to-code:setup`
- **AND** it exits 0
