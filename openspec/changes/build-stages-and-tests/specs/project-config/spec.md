## ADDED Requirements

### Requirement: The keys of the test list, the property tool and the test strategy document
The block `repo` SHALL accept three optional keys: `commands.test_scope`, a map of `command`, a list of words that is required and not empty, and `each`, `path` or `folder`, optional; `property_tool`, the name of a tool for property tests that the repo has; and `test_strategy`, the path of the test strategy document from the root of the repo. An absent key SHALL keep the behaviour of today. The check script SHALL fail and name a key whose value has the wrong kind.

#### Scenario: A test list of a Python repo
- **WHEN** a repo file holds `repo.commands.test_scope.command: [python3, -m, pytest]` and no `each`
- **THEN** the check script passes, and the runner passes each test as its path

#### Scenario: A command given as one string
- **WHEN** a repo file holds `repo.commands.test_scope.command: "pytest -q"`
- **THEN** the check script fails, names `repo.commands.test_scope.command` and says that it accepts a list of words

#### Scenario: An unknown way to pass a test
- **WHEN** a repo file holds `repo.commands.test_scope.each: file`
- **THEN** the check script fails, names `repo.commands.test_scope.each` and names `path` and `folder`

#### Scenario: A test list with no command
- **WHEN** a repo file holds `repo.commands.test_scope` with `each: folder` and no `command`
- **THEN** the check script fails and names `repo.commands.test_scope.command`

#### Scenario: The property tool and the document
- **WHEN** a repo file holds `repo.property_tool: hypothesis` and `repo.test_strategy: docs/test-strategy.md`
- **THEN** the check script passes

#### Scenario: A file of today
- **WHEN** a repo file holds none of the three keys
- **THEN** the check script passes on it, a slice runs the whole suite, the test writer writes no property test, and the repo has no test strategy document

### Requirement: Each topic of Program design has a switch
The block `repo` SHALL accept the optional map `program_design` with four optional switches, each `on` or `off`: `interfaces`, `libraries`, `errors` and `layout_and_names`. An absent switch, and an absent map, SHALL mean `on`. The check script SHALL fail and name a switch that holds another value, and a key of the map that is not one of the four.

#### Scenario: One topic off
- **WHEN** a repo file holds `repo.program_design.libraries: off`
- **THEN** the check script passes, and the other three topics are on

#### Scenario: A switch with another value
- **WHEN** a repo file holds `repo.program_design.errors: maybe`
- **THEN** the check script fails and names `repo.program_design.errors`

#### Scenario: A topic that does not exist
- **WHEN** a repo file holds `repo.program_design.tests: off`
- **THEN** the check script fails and names `repo.program_design.tests`

#### Scenario: The keys are listed
- **WHEN** the check script runs with `--keys`
- **THEN** its output holds a line for each of the four switches, each a switch and not required

## MODIFIED Requirements

### Requirement: The commands and the gates stand in the config file
The `repo.commands` block SHALL hold the check command, the test command, the test-file patterns, the two check scripts and the test list command, under the keys `check`, `test`, `test_files`, `slice_check`, `test_check` and `test_scope`. The `repo.gates` block SHALL hold `plan` and `result`, each `on` or `off`. The skills SHALL read them there and run each command through the runner. No skill SHALL read a command or a gate from `openspec/config.yaml` or the repo guide.

#### Scenario: Verify runs the test command
- **WHEN** verify runs in a repo whose `i2c.yaml` holds `repo.commands.test`
- **THEN** verify runs that command once, through the runner

#### Scenario: A gate is off
- **WHEN** `repo.gates.plan` is `off` and the write stage of the Idea phase has written a change folder
- **THEN** the plan gate has the outcome `off`
- **AND** its record names the config file as the source
