# command-runner Specification

## Purpose

Defines the command runner of the kit: how it runs a command of the config file by its key, tells its own refusal from a failure of the command, logs each run in the run folder, builds and runs the test list of a slice with each test as one argument, finds the slice that broke a test, and prints the numbers of the build report, so that every skill runs the commands of a repo in one way.

## Requirements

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

### Requirement: The runner tells its own refusal from a failure of the command
When the runner cannot run what it is asked, it SHALL run nothing, exit 125 and print one line on stderr that starts with `runner:` and says why. It SHALL refuse a key that `i2c.yaml` does not name, a slice with no block, a call that misses an option, a find with no `repo.commands.test_scope`, an empty test list, `--tests` with `--add`, a `test_scope` option on another key or a word after `--` on it, and, in a call that reads them, a change name that is a path and a base that starts with `-`.

#### Scenario: A key that the config file does not name
- **WHEN** `i2c.yaml` names no `repo.commands.slice_check`, and `runner.py run slice_check` runs
- **THEN** the runner runs nothing, exits 125, and prints one line on stderr that starts with `runner:` and names the key

#### Scenario: A slice with no block
- **WHEN** `runner.py list` runs for a slice that the design of the change holds no block for
- **THEN** the runner exits 125 and names the slice on its line

#### Scenario: A call that misses an option
- **WHEN** `runner.py list --change upload --slice S2` runs with no `--base`
- **THEN** the runner exits 125 and names `--base` on its line

#### Scenario: Find in a repo with no test list
- **WHEN** `i2c.yaml` holds no `repo.commands.test_scope`, and `runner.py find` runs
- **THEN** the runner runs nothing, exits 125, and names `repo.commands.test_scope` on its line

#### Scenario: An input that the runner does not take
- **WHEN** the runner gets an empty test list in a repo with `repo.commands.test_scope`, `--tests` with `--add`, an option of `test_scope` on another key, a word after `--` on `test_scope`, or, in a call that reads them (`list`, `find`, `numbers`, and `run test_scope` with no `--tests`), a change name that is a path such as `../upload` or a base that starts with `-` such as `--output=x`
- **THEN** the runner runs no command and no git command that reads that input, exits 125, and prints one line on stderr that starts with `runner:` and says why

### Requirement: The runner logs each run in the run folder
With `--run <run folder>`, the runner SHALL append to `commands.jsonl` in that folder one JSON object per line for each command that it runs: the time in UTC, the key, the words run, the stage, slice and part given, the commit with a mark for a changed tree, the exit code, the seconds, and the count of tests of a test list. Without `--run`, it SHALL write no log and SHALL print the seconds on one line on stderr that starts with `runner:`.

#### Scenario: A run in a run of the flow
- **WHEN** `runner.py run check --run <run folder> --stage Code --slice S2 --part g` runs a check command that exits 0
- **THEN** `commands.jsonl` in the run folder holds one more line, a JSON object with the key `check`, the stage `Code`, the slice `S2`, the part `g`, the exit code 0 and the seconds

#### Scenario: A run outside a run of the flow
- **WHEN** `runner.py run test` runs with no `--run`
- **THEN** no file is written, and stderr holds one line that starts with `runner:` and gives the seconds

#### Scenario: A run on a changed tree
- **WHEN** the working tree differs from `HEAD`, and a run with `--run` logs a command
- **THEN** the commit of its line is the short hash of `HEAD` followed by `-dirty`

#### Scenario: A failed command is logged too
- **WHEN** the command of a run with `--run` exits 1
- **THEN** the line of the log holds the exit code 1

### Requirement: The runner builds the test list of a slice
`runner.py list --change <change> --slice <S> --base <branch>` SHALL print the test list of the slice, sorted, one path per line with its source, each path once. The list SHALL hold each file that matches `repo.commands.test_files` in a tests commit since the base that no refine made void and that exists at `HEAD`, each path of the `May affect` line of the slice, and each path given with `--add`.

#### Scenario: The tests of the build so far
- **WHEN** the working branch holds a tests commit of S1 with `tests/test_upload.py` and a tests commit of S2 with `tests/test_names.py`, and the list of S2 is printed
- **THEN** the list holds both files, each with the source `tests commit`

#### Scenario: A test that the slice may affect
- **WHEN** the block of S2 holds `May affect: tests/test_store.py`
- **THEN** the list of S2 holds `tests/test_store.py` with the source `may affect`

#### Scenario: A test that the test writer adds
- **WHEN** the list of S2 is printed with `--add tests/test_quota.py`
- **THEN** the list holds `tests/test_quota.py` with the source `added`

#### Scenario: A test file that a later commit deleted
- **WHEN** a tests commit added `tests/test_old.py` and a later commit deleted it
- **THEN** the list does not hold `tests/test_old.py`

### Requirement: The runner runs the test list of a slice
`runner.py run test_scope` SHALL run the test list of a slice, or the exact list given with `--tests`. With `repo.commands.test_scope`, it SHALL run its `command` with no shell and add one argument per test: the path when `each` is `path` or absent, and the folder, once per folder, when `each` is `folder`. Without that key, it SHALL run `repo.commands.test`, the whole suite, and its line of the log SHALL say so.

#### Scenario: A list of two tests
- **WHEN** `repo.commands.test_scope` holds `command: [python3, -m, pytest]`, and the list of a slice holds two files
- **THEN** the runner runs `python3 -m pytest` with the two paths as two more arguments, with no shell

#### Scenario: Each test as its folder
- **WHEN** `each` is `folder`, and the list holds two files of one folder
- **THEN** the runner adds that folder once as one argument

#### Scenario: A repo with no test list
- **WHEN** `i2c.yaml` holds no `repo.commands.test_scope`, and `runner.py run test_scope` runs for a slice
- **THEN** the runner runs the command of `repo.commands.test`, and the line of the log says that the whole suite ran

### Requirement: The runner passes each test of the list as one argument
The runner SHALL pass each path of a test list to the command as one argument, with no shell, whatever the path holds. A path that holds a space, a quote, a semicolon, a `$` or a backquote SHALL reach the command as the same one argument, apart from the `./` before a path that starts with `-`, and SHALL run no other command. A path that starts with `-` SHALL reach it as `./<path>`, one argument that the command cannot read as an option.

#### Scenario: A file name with a semicolon
- **WHEN** the test list holds the path `tests/a; touch pwned.py`
- **THEN** the command gets that path as one argument, and no file `pwned` is created

#### Scenario: A file name with a command in it
- **WHEN** the test list holds the path `tests/$(touch pwned).py`
- **THEN** the command gets that path as one argument, unchanged, and no file `pwned` is created

#### Scenario: A file name with a space
- **WHEN** the test list holds the path `tests/upload names.py`
- **THEN** the command gets `tests/upload names.py` as one argument

#### Scenario: A file name that starts with a dash
- **WHEN** the test list holds the path `--version_test.py`
- **THEN** the command gets `./--version_test.py` as one argument, and does not read it as an option

### Requirement: The runner finds the slice that broke a test
`runner.py find --base <branch> --test <path>...` SHALL run the given tests through `repo.commands.test_scope` at each code commit since the base, oldest first, each in a scratch checkout that it removes after. A code commit holds no `Tests-For` trailer and changes a file outside `openspec/`. It SHALL print the first commit where a test fails, its title and the slice of the nearest tests commit before it, and exit 0; with no such commit, it SHALL exit 1.

#### Scenario: The second slice broke a test
- **WHEN** a test passes at the code commit of S1 and fails at the code commit of S2
- **THEN** find prints the commit of S2, its title and the slice S2, and exits 0

#### Scenario: No commit fails
- **WHEN** the given test passes at each code commit
- **THEN** find exits 1

#### Scenario: The checkout is left as it was
- **WHEN** find has run
- **THEN** `git status` of the checkout shows what it showed before, and no scratch checkout of find is left

### Requirement: The runner prints the numbers of the build report
`runner.py numbers --run <run folder> --base <branch>` SHALL print the numbers of the build report as Markdown tables: for each slice, the count of its scenarios (the distinct `Scenario:` lines that its tests commits add), the count of its tests (the `Fails when:` lines that they add), and the seconds of each run of its test list from the log; and the seconds of each run of the whole suite from the log, with its stage.

#### Scenario: Two slices and three runs of the whole suite
- **WHEN** the log holds a run of `test` in the stage Set-up, test-list runs of S1 and S2, and two runs of `test` in the stage Whole suite and docs
- **THEN** the numbers hold one row for S1 and one for S2, and three rows for the whole suite, each with its stage and its seconds

#### Scenario: A slice whose tests name no scenario
- **WHEN** the tests commit of S1 adds tests with no `Scenario:` line
- **THEN** the row of S1 gives 0 scenarios

### Requirement: Every skill runs a command of the config file through the runner
Each skill that runs a command of `repo.commands` (build, commit, verify and the Idea phase) SHALL run it through the runner, with `--run` and the stage where the run of the flow has a run folder. No skill SHALL run such a command by hand.

#### Scenario: The commit skill runs the check command
- **WHEN** the text of the commit skill is read
- **THEN** it runs the check command with `runner.py run check`

#### Scenario: The build runs the whole suite
- **WHEN** the text of the slice-build skill is read
- **THEN** each run of the test command, of the check command and of the test list names the runner, with `--run` and the stage

### Requirement: The runner adds the base to the lead tools
For `coverage` and `planted_bugs`, `runner.py run` SHALL take `--base <branch>`, and SHALL add the commit where the working branch left that branch as the last word of the command, quoted. Without `--base`, it SHALL refuse with 125 and run nothing.

#### Scenario: The base reaches the planted-bug command
- **WHEN** `i2c.yaml` holds `repo.commands.planted_bugs: "gremlins unleash --diff"`, and `runner.py run planted_bugs --base main` runs on a branch that left `main` at commit `3f2a9c1`
- **THEN** the command runs as `gremlins unleash --diff` with the full hash of `3f2a9c1` added as its last argument

#### Scenario: A lead tool with no base
- **WHEN** `runner.py run coverage` runs with no `--base`
- **THEN** the runner exits 125, prints one line on stderr that starts with `runner:`, and runs nothing

### Requirement: The runner takes the stages of verify
`--stage` SHALL take each stage of the build, each stage of verify and each stage of Ship. The stages of verify are Intake, Mechanical checks, Reading checks, Report and verdict, and Fix round. The stages of Ship are Final review, Push and checks, Archive, and Ready and merge. It SHALL refuse any other stage, the stage Result gate and hand-off included.

#### Scenario: A stage of verify
- **WHEN** `runner.py run test --run <run folder> --stage "Mechanical checks"` runs
- **THEN** the line of the log holds the stage `Mechanical checks`

#### Scenario: A stage of Ship
- **WHEN** `runner.py run test --run <run folder> --stage "Push and checks"` runs
- **THEN** the line of the log holds the stage `Push and checks`

#### Scenario: The retired stage is refused
- **WHEN** `runner.py run test --run <run folder> --stage "Result gate and hand-off"` runs
- **THEN** the runner refuses the stage and runs nothing
