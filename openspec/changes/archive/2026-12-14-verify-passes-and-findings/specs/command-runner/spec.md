## ADDED Requirements

### Requirement: The runner adds the base to the lead tools
For `coverage` and `planted_bugs`, `runner.py run` SHALL take `--base <branch>`, and SHALL add the commit where the working branch left that branch as the last word of the command, quoted. Without `--base`, it SHALL refuse with 125 and run nothing.

#### Scenario: The base reaches the planted-bug command
- **WHEN** `i2c.yaml` holds `repo.commands.planted_bugs: "gremlins unleash --diff"`, and `runner.py run planted_bugs --base main` runs on a branch that left `main` at commit `3f2a9c1`
- **THEN** the command runs as `gremlins unleash --diff` with the full hash of `3f2a9c1` added as its last argument

#### Scenario: A lead tool with no base
- **WHEN** `runner.py run coverage` runs with no `--base`
- **THEN** the runner exits 125, prints one line on stderr that starts with `runner:`, and runs nothing

### Requirement: The runner takes the stages of verify
`--stage` SHALL take each stage of the build and each stage of verify: Intake, Mechanical checks, Reading checks, Report and verdict, Fix round, and Result gate and hand-off. It SHALL refuse any other stage.

#### Scenario: A stage of verify
- **WHEN** `runner.py run test --run <run folder> --stage "Mechanical checks"` runs
- **THEN** the line of the log holds the stage `Mechanical checks`

## MODIFIED Requirements

### Requirement: The runner runs a command of the config file by its key
The kit SHALL hold one command runner, `runner.py` in the folder of the slice-build skill. `runner.py run <key>` SHALL run the command of `repo.commands.<key>` (`check`, `test`, `slice_check`, `test_check`, `test_scope`, `coverage`, `planted_bugs` or `doc_examples`) from the root of the repo, and SHALL exit with its exit code. A command of every key but `test_scope` SHALL run through the shell as it is written, and each word after `--` SHALL be added to it as one quoted argument.

#### Scenario: The check command passes
- **WHEN** `i2c.yaml` names a check command that exits 0, and `runner.py run check` runs
- **THEN** the runner runs that command once and exits 0

#### Scenario: The test command fails
- **WHEN** `i2c.yaml` names a test command that exits 3, and `runner.py run test` runs
- **THEN** the runner exits 3

#### Scenario: Extra words reach the command
- **WHEN** `runner.py run test -- -k upload` runs
- **THEN** the command of `repo.commands.test` runs with `-k` and `upload` added as two arguments

#### Scenario: The examples of the docs
- **WHEN** `i2c.yaml` holds `repo.commands.doc_examples`, and `runner.py run doc_examples` runs
- **THEN** the runner runs that command as it is written, with no base
