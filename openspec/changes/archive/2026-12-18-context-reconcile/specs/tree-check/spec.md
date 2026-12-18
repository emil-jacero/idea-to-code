## MODIFIED Requirements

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

## ADDED Requirements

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
