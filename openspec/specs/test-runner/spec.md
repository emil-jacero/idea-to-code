# test-runner Specification

## Purpose

Defines the test runner of this repo, `maintainer/run_tests.py`: it runs each test file in its own process, at most N at once, reports each file and the whole run, and exits by the result, so that the suite runs in minutes and the repo names it as its test command.

## Requirements

### Requirement: The runner runs each test file in its own process
`python3 maintainer/run_tests.py [--jobs N] [pattern ...]` SHALL run each `maintainer/test_*.py` file whose name matches a pattern (every file when it gets no pattern) as `python3 -m unittest <module>` in its own process, at most N at once. N SHALL default to the number of CPUs. The runner SHALL use the standard library only.

#### Scenario: Every file runs
- **GIVEN** a folder of three small test files
- **WHEN** `python3 maintainer/run_tests.py` runs on that folder with no pattern
- **THEN** each of the three files runs once, in a process of its own

#### Scenario: A pattern picks files
- **GIVEN** a folder of test files `test_a.py`, `test_b.py` and `test_ab.py`
- **WHEN** the runner runs with the pattern `test_a`
- **THEN** `test_a.py` and `test_ab.py` run, and `test_b.py` does not

#### Scenario: No more than N at once
- **GIVEN** a folder of four test files that each sleep for one second
- **WHEN** the runner runs with `--jobs 2`
- **THEN** the run takes at least two seconds

### Requirement: The runner reports each file and the whole run
The runner SHALL print one line for each file, with its result, its time and its name, and one summary line at the end with the number of files that passed, failed and errored. It SHALL print the output of a file that fails or errors under its line.

#### Scenario: A mixed run
- **GIVEN** a folder with one file that passes, one that fails and one that errors on import
- **WHEN** the runner runs on that folder
- **THEN** it prints three lines, the output of the two files that did not pass, and a summary that counts one pass, one failure and one error

### Requirement: The runner exits by the result
The runner SHALL exit 0 when every file passes, 1 when a file fails or errors, and 2 on a wrong call: an option that does not exist, a value of `--jobs` that is no whole number above zero, or a pattern that matches no file.

#### Scenario: All pass
- **WHEN** the runner runs on a folder of files that all pass
- **THEN** it exits 0

#### Scenario: One fails
- **WHEN** the runner runs on a folder where one file fails
- **THEN** it exits 1

#### Scenario: A wrong call
- **WHEN** the runner runs with `--jobs 0`
- **THEN** it exits 2 and prints what it expects

#### Scenario: A pattern that matches nothing
- **WHEN** the runner runs with a pattern that matches no file
- **THEN** it exits 2

### Requirement: The repo names the runner as its test command
`repo.commands.test` of the `i2c.yaml` of this repo SHALL be `python3 maintainer/run_tests.py`, and the test step of `.github/workflows/ci.yml` SHALL run the same command.

#### Scenario: The test command
- **WHEN** `i2c.yaml` of this repo is read
- **THEN** `repo.commands.test` is `python3 maintainer/run_tests.py`

#### Scenario: The CI step
- **WHEN** `.github/workflows/ci.yml` is read
- **THEN** its test step runs `python3 maintainer/run_tests.py`

### Requirement: A file that measures time runs alone
The runner SHALL run each test file that holds the line `RUN_ALONE = True` only after every other file of the run has ended, one such file at a time, so that the load of the other files does not change what its tests measure. Such a file SHALL count in the report and in the last line as any other file.

#### Scenario: A file that measures time runs alone
- **GIVEN** a folder of three test files, where `test_c.py` holds the line `RUN_ALONE = True` and each file writes the time it starts and ends
- **WHEN** `python3 maintainer/run_tests.py` runs on that folder with `--jobs 3`
- **THEN** `test_c.py` starts after `test_a.py` and `test_b.py` have ended, and the last line counts three files
