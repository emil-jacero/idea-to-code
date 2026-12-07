## MODIFIED Requirements

### Requirement: Reference documents under docs/reference
The repository SHALL hold the workflow reference as ten Markdown documents under `docs/reference/`: `README.md`, `explore.md`, `propose.md`, `build.md`, `verify.md`, `pull-request-and-archive.md`, `other-roads.md`, `optional-parts.md`, `setup.md` and `operations.md`. `WORKFLOW.md` SHALL NOT exist, and no file of the public tree outside `openspec/` and `CHANGELOG.md` SHALL name it. `maintainer/check_tree.py` SHALL fail when one of these rules is broken.

#### Scenario: The repo holds the nine documents and no WORKFLOW.md
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, each of the ten documents exists under `docs/reference/`, and `WORKFLOW.md` does not exist

#### Scenario: A missing reference document fails check_tree.py
- **GIVEN** a copy of the repo tree without `docs/reference/operations.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/operations.md` and exits non-zero

#### Scenario: A WORKFLOW.md at the root fails check_tree.py
- **GIVEN** a copy of the repo tree with a file `WORKFLOW.md` at its root
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `WORKFLOW.md` and exits non-zero

#### Scenario: A file that names WORKFLOW.md fails check_tree.py
- **GIVEN** a copy of the repo tree where `README.md` holds the text `WORKFLOW.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `README.md` and the line, and exits non-zero

#### Scenario: A change folder may name WORKFLOW.md
- **GIVEN** a copy of the repo tree where a file under `openspec/` holds the text `WORKFLOW.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check reports no failure for that file

#### Scenario: The changelog may name WORKFLOW.md
- **GIVEN** a copy of the repo tree where `CHANGELOG.md` holds the text `WORKFLOW.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check reports no failure for that file

### Requirement: Skill mechanics stay in the skills
The documents under `docs/reference/` SHALL keep the rules of the flow and its optional parts, and SHALL give exact shell check lines, git trailer syntax and JSON fields by a relative link to the owning file under `skills/`. Together the ten documents SHALL hold fewer than 21,500 words. `maintainer/check_tree.py` SHALL check every relative link of every reference document, and SHALL fail when the documents reach the cap.

#### Scenario: The reference documents link to the owning skill files
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, the reference documents link to at least four files under `skills/` in at least three skill folders, and together they hold fewer than 21,500 words

#### Scenario: A link to a missing skill file fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` links to `../../skills/slice-build/MISSING.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md`, the line and the link, and exits non-zero

#### Scenario: A link to a missing heading fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/README.md` links to `build.md#no-such-heading`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/README.md`, the line and the link, and exits non-zero

#### Scenario: Reference documents at the baseline size fail check_tree.py
- **GIVEN** a copy of the repo tree where the documents under `docs/reference/` hold 21,500 words or more together
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names the word count and exits non-zero

## ADDED Requirements

### Requirement: The reference document of the runbook road
`docs/reference/operations.md` SHALL hold the rules of the runbook road: the three runbook commands, the form of a runbook and of a run plan, the record of every run and the gates. It SHALL link to the `runbook` skill for the form and the check script, and `docs/reference/README.md` SHALL list it.

#### Scenario: The reference lists the runbook road
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, `docs/reference/README.md` links to `operations.md`, and `operations.md` links to a file under `skills/runbook/`
