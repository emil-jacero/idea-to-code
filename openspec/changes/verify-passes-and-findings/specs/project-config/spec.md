## ADDED Requirements

### Requirement: The keys of verify
The block `repo` MAY hold four keys of verify, each optional: `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples`, each a command as text that is not empty, and `repo.verify.full_pass_at`, a whole number of 1 or more. The check script SHALL refuse a wrong value and name the key and the kind it accepts. An absent command SHALL turn its step off.

#### Scenario: A repo with the three commands
- **WHEN** `i2c.yaml` holds `repo.commands.coverage: "sh scripts/coverage.sh"`, `repo.commands.planted_bugs: "gremlins unleash --diff"` and `repo.commands.doc_examples: "python3 -m doctest README.md"`
- **THEN** the check script passes

#### Scenario: A count of zero
- **WHEN** `i2c.yaml` holds `repo.verify.full_pass_at: 0`
- **THEN** the check script exits 1 and names `repo.verify.full_pass_at` and a whole number of 1 or more

#### Scenario: A command that is no text
- **WHEN** `i2c.yaml` holds `repo.commands.coverage` as a list
- **THEN** the check script exits 1 and names `repo.commands.coverage` and text

#### Scenario: The keys of verify are listed
- **WHEN** the check script runs with `--keys`
- **THEN** it lists the four keys, each with its kind and `not required`

#### Scenario: A file with none of the keys
- **WHEN** a file of version 7 holds none of the four keys
- **THEN** the check script passes, and verify runs no lead tool and no examples, and takes the count 3

## MODIFIED Requirements

### Requirement: The commands and the gates stand in the config file
The `repo.commands` block SHALL hold the check command, the test command, the test-file patterns, the two check scripts and the test list command, under the keys `check`, `test`, `test_files`, `slice_check`, `test_check` and `test_scope`. The `repo.gates` block SHALL hold `plan` and `result`, each `on` or `off`. The skills SHALL read them there and run each command through the runner. No skill SHALL read a command or a gate from `openspec/config.yaml` or the repo guide.

#### Scenario: Verify runs the test command
- **WHEN** verify runs in a repo whose `i2c.yaml` holds `repo.commands.test`
- **THEN** verify runs that command once on each pass, through the runner

#### Scenario: A gate is off
- **WHEN** `repo.gates.plan` is `off` and the write stage of the Idea phase has written a change folder
- **THEN** the plan gate has the outcome `off`
- **AND** its record names the config file as the source
