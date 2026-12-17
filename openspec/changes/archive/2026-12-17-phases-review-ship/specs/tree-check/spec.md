## MODIFIED Requirements

### Requirement: The tree check fails on no wording
The tree check SHALL NOT fail on wording, such as a fixed phrase, a retired string, a dash, a list of stages or a glossary term.

#### Scenario: A missing fixed phrase passes
- **GIVEN** a copy of the repo tree where `docs/reference/setup.md` does not hold the sentence that names the four step commands
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check reports no failure for that file

## ADDED Requirements

### Requirement: The tree check holds the four step commands and their folders
The tree check SHALL hold that the step commands are `build`, `idea`, `ship` and `verify`, that `skills/` holds twenty-four folders, and that the folder of the ship command, `skills/ship/`, holds `SKILL.md` and no other file.

#### Scenario: The folder of the ship command is missing
- **GIVEN** a copy of the repo tree without the folder `skills/ship/`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `skills/ship` and exits non-zero

#### Scenario: Another file in the folder of the ship command
- **GIVEN** a copy of the repo tree where `skills/ship/` holds a file `notes.md` beside `SKILL.md`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `skills/ship/notes.md` and exits non-zero

#### Scenario: The repo tree as it stands
- **WHEN** `maintainer/check_tree.py` runs on the repo
- **THEN** it finds the step commands `build`, `idea`, `ship` and `verify` and twenty-four folders under `skills/`, and reports no failure for them
