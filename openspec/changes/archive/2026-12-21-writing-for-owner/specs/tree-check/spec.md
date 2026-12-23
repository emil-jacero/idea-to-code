# Spec Delta

## MODIFIED Requirements

### Requirement: The tree check holds the four step commands and their folders
The tree check SHALL hold that the step commands are `build`, `idea`, `ship` and `verify`, that `skills/` holds twenty-five folders, the folder `writing-for-owner` among them, and that the folder of the ship command, `skills/ship/`, holds `SKILL.md` and `FAILURES.md` and no other file.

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
- **THEN** it finds the step commands `build`, `idea`, `ship` and `verify` and twenty-five folders under `skills/`, and reports no failure for them

#### Scenario: A tree without the folder of the new skill
- **GIVEN** a copy of the repo tree without the folder `skills/writing-for-owner/`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `writing-for-owner` as missing and exits non-zero
