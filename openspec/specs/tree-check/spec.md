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
