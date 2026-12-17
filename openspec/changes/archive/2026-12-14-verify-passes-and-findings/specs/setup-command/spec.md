## ADDED Requirements

### Requirement: Setup asks the three commands of verify
In a fresh repo, setup SHALL ask three questions after its questions on the other commands: one for each of `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples`. Each SHALL offer none, which writes no key, and SHALL recommend a command that the repo shows in a task file, a make file or a package file. Setup SHALL install no tool and SHALL ask nothing for `repo.verify.full_pass_at`.

#### Scenario: A repo that shows a coverage script
- **WHEN** the owner runs setup in a fresh repo whose package file holds a script `coverage`
- **THEN** the question on `repo.commands.coverage` recommends that script, and on that answer `i2c.yaml` holds `repo.commands.coverage` with the command of the script

#### Scenario: No tool for planted bugs
- **WHEN** the owner answers none to the question on `repo.commands.planted_bugs`
- **THEN** `i2c.yaml` holds no `repo.commands.planted_bugs`, and setup installs no tool

#### Scenario: A repo that shows no command
- **WHEN** the owner runs setup in a fresh repo with no task file, no make file and no package file
- **THEN** each of the three questions offers none, and recommends no command

#### Scenario: A repo migrated from version 6
- **WHEN** setup migrates a repo whose `i2c.yaml` is of version 6
- **THEN** setup asks the three questions, one for each of the three commands, with none as an answer
- **AND** it asks no question for `repo.verify.full_pass_at`

### Requirement: The template of the verify rules holds only the rules of a repo
The template of the verify rules, `examples/verify.md`, which setup copies to `openspec/verify.md`, SHALL hold no check that verify runs with a reader of its own: no check of the code review and no check for unasked work.

#### Scenario: A fresh repo's verify rules
- **WHEN** setup copies the verify rules into a repo
- **THEN** `openspec/verify.md` holds no check of the code review and no check for unasked work, and keeps the other parts of the template

## MODIFIED Requirements

### Requirement: Setup writes the current version
Setup SHALL write `version` with the current version as the first line of each `i2c.yaml` that it creates. The conversion of the old places SHALL do the same.

#### Scenario: A fresh repo
- **WHEN** setup writes the first `i2c.yaml` of a repo
- **THEN** the first line of the file is the line of the current version, `version: 7`
