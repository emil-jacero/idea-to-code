# Spec Delta

## ADDED Requirements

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
The `parts` block SHALL hold one switch, `on` or `off`, for each of these optional parts: the enhancement store, tracker issues, many repos in one workspace, releases from commit types, specs, side steps, the glossary with decision records, check scripts, and Plannotator. The two keys of the `gates` block SHALL be the switch of the owner gates. The `parts` block with each of its keys and the `gates` block with both of its keys SHALL be required.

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

## MODIFIED Requirements

### Requirement: An absent key keeps its default
A key of the `commands` block, of the `rules` block or of the `agents` block that `i2c.yaml` does not state SHALL keep the default of the skill that reads it.

#### Scenario: No word cap in the file
- **WHEN** `i2c.yaml` holds no `rules.pull_request.word_cap`
- **THEN** the pull request skill uses its default of 250 words

#### Scenario: No model for a size
- **WHEN** `i2c.yaml` holds `agents.models.large` and no `agents.models.medium`
- **THEN** a medium sub-agent runs on the default model of the table

## REMOVED Requirements

### Requirement: One config file per repo
**Reason**: The config file gains a sixth block, `agents`, and the scenario "A sixth block" of this requirement would name a block that the file accepts.
**Migration**: The requirement "One config file with six blocks" holds the same rule with `agents` in its list of blocks.

### Requirement: Each optional part has a switch
**Reason**: The list of parts loses the chief of staff, whose part is now the value `chief` of `agents.autonomy`, and gains Plannotator. Three scenarios of this requirement name `parts.chief_of_staff`.
**Migration**: The requirement "The parts block holds one switch per optional part" holds the new list. Setup turns `parts.chief_of_staff: on` into `agents.autonomy: chief`, and removes `parts.chief_of_staff: off`.

### Requirement: The review tool is a setting
**Reason**: The review tool `plannotator | none` becomes the switch `parts.plannotator`, and the old Review page of Plannotator is no longer used at an owner gate.
**Migration**: The requirement "Plannotator is one switch" holds the switch. Setup turns `plannotator` into `on` and `none` into `off`.

### Requirement: A workspace may override the review tool
**Reason**: The key of the workspace block follows the switch: `workspace.review_tool` becomes `workspace.plannotator`.
**Migration**: The requirement "A workspace may override the switch of Plannotator" holds the same rule for the new key. Setup names the new key for the file of the workspace.
