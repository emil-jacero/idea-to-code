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

### Requirement: The agents block is optional
The `agents` block SHALL hold only the key `autonomy` and the block `models`. `agents.autonomy` SHALL be `step`, `gate` or `plan`. The `models` block SHALL hold only the keys `small`, `medium` and `large`, each the name of a model as text. The block and each of its keys SHALL be optional. The check script SHALL pass on a file with no `agents` block, and SHALL fail and name the key on any other key in the block and on a value that a key does not accept.

#### Scenario: No agents block
- **WHEN** `i2c.yaml` holds no `agents` block
- **THEN** the check script passes
- **AND** each run of the repo has the autonomy `step` unless its run file names another

#### Scenario: The project sets a default autonomy
- **WHEN** `i2c.yaml` holds `agents.autonomy: gate`
- **THEN** the check script passes

#### Scenario: A value that is no autonomy
- **WHEN** `i2c.yaml` holds `agents.autonomy: fast`
- **THEN** the check script fails, and names the key and the three values that it accepts

#### Scenario: One model and no autonomy
- **WHEN** `i2c.yaml` holds `agents.models.large` and no other key of the block
- **THEN** the check script passes

#### Scenario: An unknown size
- **WHEN** `i2c.yaml` holds `agents.models.huge`
- **THEN** the check script fails and names the key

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
**Reason**: The config file gains a sixth block, `agents`, and the scenario "A sixth block" of this requirement would then name a block that the file accepts.
**Migration**: The requirement "One config file with six blocks" holds the same rule with `agents` in its list of blocks. A file that passed the check script before still passes.
