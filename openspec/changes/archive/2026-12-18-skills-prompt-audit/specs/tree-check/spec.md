# Spec Delta

## ADDED Requirements

### Requirement: The tree check prints the size of each large skill file and fails nothing for it
The tree check SHALL print one line that starts with `NOTE` for each `SKILL.md` under `skills/` whose body holds more than 20,000 characters. The body is the text after the front matter. The line SHALL name the file, the count of characters and the figure. A size line SHALL NOT change the exit code, the count of checks or the count of failures. The tree check SHALL print no size line for any other file.

#### Scenario: A skill file over the figure
- **GIVEN** a copy of the repo tree where the body of `skills/tdd/SKILL.md` holds 20,001 characters
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the output holds one line that starts with `NOTE` and names `size`, `skills/tdd/SKILL.md`, `20001 characters` and `over 20000`

#### Scenario: A skill file at the figure
- **GIVEN** a copy of the repo tree where the body of `skills/tdd/SKILL.md` holds 20,000 characters
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** no line that starts with `NOTE` names `skills/tdd/SKILL.md`

#### Scenario: The front matter is not counted
- **GIVEN** a copy of the repo tree where `skills/tdd/SKILL.md` holds more than 20,000 characters as a whole, and its body holds 19,990
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** no line that starts with `NOTE` names `skills/tdd/SKILL.md`

#### Scenario: A skill file with no front matter
- **GIVEN** a copy of the repo tree where `skills/tdd/SKILL.md` holds no front matter and 20,001 characters
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the output holds a size line that names `skills/tdd/SKILL.md` and `20001 characters`

#### Scenario: Two skill files over the figure
- **GIVEN** a copy of the repo tree where the bodies of `skills/tdd/SKILL.md` and of `skills/research/SKILL.md` each hold 20,001 characters
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the size line of `skills/research/SKILL.md` stands before the size line of `skills/tdd/SKILL.md`, and both stand after the last line of a check and before the summary line

#### Scenario: A size line fails nothing
- **GIVEN** two copies of the repo tree that differ only in the body of `skills/tdd/SKILL.md`, which holds 20,001 characters in the second copy
- **WHEN** `maintainer/check_tree.py --tree` runs on each copy
- **THEN** both runs end with the same exit code and the same summary line, and the second run prints no `FAIL` line that the first run does not print

#### Scenario: A failed check with a size line
- **GIVEN** a copy of the repo tree where the body of `skills/tdd/SKILL.md` holds 20,001 characters, and where another skill file holds a link to a file that does not exist
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the output holds the size line of `skills/tdd/SKILL.md` and the `FAIL` line of the link, and the check exits non-zero

#### Scenario: A reference file is not measured
- **GIVEN** a copy of the repo tree where `skills/grilling/LEDGER.md` holds more than 20,000 characters
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** no line that starts with `NOTE` names `skills/grilling/LEDGER.md`

#### Scenario: A wrong call prints no size line
- **WHEN** `maintainer/check_tree.py` runs with an option that it does not know
- **THEN** it prints its usage line and no line that starts with `NOTE`, and exits with the code 2

#### Scenario: A tree that is no folder prints no size line
- **WHEN** `maintainer/check_tree.py --tree` runs with a path that is no folder
- **THEN** it prints one `FAIL` line that names the path and no line that starts with `NOTE`, and exits with the code 1

### Requirement: The tree check takes the refine file as a file of the idea command
The tree check SHALL take `REFINE.md` as a file of the folder of the idea command, `skills/idea/`, beside `SKILL.md`, `LEVELS.md`, `WRITE.md` and `SECTIONS.md`. It SHALL still fail on any other file in that folder.

#### Scenario: The refine file in the folder of the idea command
- **GIVEN** a copy of the repo tree where `skills/idea/` holds a file `REFINE.md`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check reports no failure for `skills/idea/REFINE.md`

#### Scenario: Another file in the folder of the idea command
- **GIVEN** a copy of the repo tree where `skills/idea/` holds a file `notes.md`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `skills/idea/notes.md` and exits non-zero

## MODIFIED Requirements

### Requirement: The tree check holds the four step commands and their folders
The tree check SHALL hold that the step commands are `build`, `idea`, `ship` and `verify`, that `skills/` holds twenty-four folders, and that the folder of the ship command, `skills/ship/`, holds `SKILL.md` and `FAILURES.md` and no other file.

#### Scenario: The folder of the ship command is missing
- **GIVEN** a copy of the repo tree without the folder `skills/ship/`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `skills/ship` and exits non-zero

#### Scenario: The failures file in the folder of the ship command
- **GIVEN** a copy of the repo tree where `skills/ship/` holds `SKILL.md` and `FAILURES.md`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check reports no failure for `skills/ship/FAILURES.md`

#### Scenario: Another file in the folder of the ship command
- **GIVEN** a copy of the repo tree where `skills/ship/` holds a file `notes.md` beside `SKILL.md` and `FAILURES.md`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `skills/ship/notes.md` and exits non-zero

#### Scenario: The repo tree as it stands
- **WHEN** `maintainer/check_tree.py` runs on the repo
- **THEN** it finds the step commands `build`, `idea`, `ship` and `verify` and twenty-four folders under `skills/`, and reports no failure for them
