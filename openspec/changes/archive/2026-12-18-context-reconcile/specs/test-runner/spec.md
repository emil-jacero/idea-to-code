## ADDED Requirements

### Requirement: A file that measures time runs alone
The runner SHALL run each test file that holds the line `RUN_ALONE = True` only after every other file of the run has ended, one such file at a time, so that the load of the other files does not change what its tests measure. Such a file SHALL count in the report and in the last line as any other file.

#### Scenario: A file that measures time runs alone
- **GIVEN** a folder of three test files, where `test_c.py` holds the line `RUN_ALONE = True` and each file writes the time it starts and ends
- **WHEN** `python3 maintainer/run_tests.py` runs on that folder with `--jobs 3`
- **THEN** `test_c.py` starts after `test_a.py` and `test_b.py` have ended, and the last line counts three files
