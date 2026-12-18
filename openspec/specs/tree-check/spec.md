# tree-check Specification

## Purpose

Defines what the tree check of this repo, `maintainer/check_tree.py`, reads and checks: the files that git would commit, and only the checks that a tool, a link or a leak guard relies on, so that it fails on no wording and keeps its leak guards.

## Requirements

### Requirement: The tree check reads the files that git would commit
Run with no `--tree` option, `maintainer/check_tree.py` SHALL read the files that `git ls-files --cached --others --exclude-standard` lists from the root of the repo, and SHALL read no file that git ignores. The checks that look for a folder on disk SHALL use the same list. Run with `--tree <folder>`, it SHALL read every file of that folder, as before.

#### Scenario: An ignored file is not read
- **GIVEN** a git repo whose `.gitignore` names `.i2c/`, and a file under `.i2c/` that holds a local path
- **WHEN** `maintainer/check_tree.py` runs on that repo
- **THEN** the check reports no failure for that file

#### Scenario: An untracked file is read
- **GIVEN** a git repo with a new file under `skills/` that git does not track yet and does not ignore, and that holds a local path
- **WHEN** `maintainer/check_tree.py` runs on that repo
- **THEN** the check fails, names that file and the line, and exits non-zero

#### Scenario: A copied folder is walked
- **GIVEN** a folder that is no git repo, with a file that holds a local path
- **WHEN** `maintainer/check_tree.py --tree <folder>` runs
- **THEN** the check fails, names that file and exits non-zero

### Requirement: The tree check keeps only checks that a tool, a link or a leak guard relies on
The tree check SHALL fail on a leak, an unreadable manifest, a link or anchor that does not resolve, a failed strict validation of Antigravity, a version that differs between its four places, a config key of the old form and a name of the old ledger tool or its files. It SHALL also fail on a file that another file names and that is missing, a skill folder that the harness would not load, and a step command whose front matter the harness cannot read.

#### Scenario: A manifest that does not parse
- **GIVEN** a copy of the repo tree where `.claude-plugin/plugin.json` is not valid JSON
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `.claude-plugin/plugin.json` and exits non-zero

#### Scenario: A dead link fails
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` links to `../../skills/slice-build/MISSING.md`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md`, the line and the link, and exits non-zero

#### Scenario: A step command whose name differs from its folder
- **GIVEN** a copy of the repo tree where `skills/build/SKILL.md` holds the front matter `name: builds`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `skills/build/SKILL.md` and exits non-zero

#### Scenario: A version that differs between its places
- **GIVEN** a copy of the repo tree where `CURRENT_VERSION` of `skills/setup/check_config.py` differs from the version of `examples/i2c.yaml`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names both places and exits non-zero

#### Scenario: A skill folder is missing
- **GIVEN** a copy of the repo tree without the folder `skills/verify/`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `skills/verify` and exits non-zero

### Requirement: The tree check fails on no wording
The tree check SHALL NOT fail on wording, such as a fixed phrase, a retired string, a dash, a list of stages or a glossary term.

#### Scenario: A missing fixed phrase passes
- **GIVEN** a copy of the repo tree where `docs/reference/setup.md` does not hold the sentence that names the four step commands
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check reports no failure for that file

### Requirement: The tree check keeps its leak guards
`maintainer/check_tree.py` SHALL keep both of its leak guards for every file that it reads: the guard that fails on a local path or an email address, and the guard that fails on a word of the private list. A change to the other checks of the tree check SHALL NOT weaken either guard.

#### Scenario: A local path in a skill
- **GIVEN** a copy of the repo tree where `skills/idea/SKILL.md` holds a local path to the home folder of a user
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `skills/idea/SKILL.md` and the line, and exits non-zero

#### Scenario: A local path in a document outside skills
- **GIVEN** a copy of the repo tree where `docs/reference/setup.md` holds a local path to the home folder of a user
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `docs/reference/setup.md` and exits non-zero

#### Scenario: A private word
- **GIVEN** a copy of the repo tree where `README.md` holds a word of the private list
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy with the private list given
- **THEN** the check fails, names `README.md` and exits non-zero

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

### Requirement: The kit names no part of the old ledger tool
No file under `skills/`, `hooks/` or `docs/reference/`, and not `README.md`, SHALL name `ledger.py`, `questions.yaml`, `run.yaml` or `idea-to-code:ledger`. The tree check SHALL fail on such a name and SHALL name the file and the line. In a Python file, only its strings and its comments SHALL count. The converter `skills/context/context-convert.py`, the migration guide and the migration program are left out, because they name the old files that they read or move.

#### Scenario: An old call in a skill
- **GIVEN** a copy of the repo tree where `skills/tdd/SKILL.md` holds a line that runs `ledger.py`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `skills/tdd/SKILL.md`, the line and `ledger.py`, and exits non-zero

#### Scenario: An old file named in a hook
- **GIVEN** a copy of the repo tree where a comment of `hooks/compaction.py` names `run.yaml`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check fails, names `hooks/compaction.py` and the line, and exits non-zero

#### Scenario: The converter names the old files
- **GIVEN** a copy of the repo tree where the docstring of `skills/context/context-convert.py` names `questions.yaml`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check reports no failure for that file

#### Scenario: The migration guide names an old file
- **GIVEN** a copy of the repo tree where `skills/setup/MIGRATE.md` names `questions.yaml`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check reports no failure for that file

#### Scenario: A change folder names the old files
- **GIVEN** a copy of the repo tree where a file under `openspec/changes/` names `run.yaml`
- **WHEN** `maintainer/check_tree.py --tree` runs on that copy
- **THEN** the check reports no failure for that file
