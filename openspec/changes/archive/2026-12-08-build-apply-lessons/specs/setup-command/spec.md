# Spec Delta

## ADDED Requirements

### Requirement: Setup deletes the OpenSpec skills the flow never loads
After `openspec init` or `openspec update`, setup SHALL delete, in `.agents/skills/` and `.claude/skills/` of the repo, the seven generated OpenSpec skills that the flow never loads: apply-change, ff-change, onboard, bulk-archive-change, new-change, continue-change and update-change, each with the prefix `openspec-`. It SHALL keep the other five. It SHALL list each deleted folder at its end, and commit nothing.

#### Scenario: A fresh repo
- **WHEN** the owner runs setup in a repo with no `openspec/` folder, and answers its questions
- **THEN** the OpenSpec skill folders of the repo are exactly the five kept skills
- **AND** the repo guide holds the guard line of the build
- **AND** `git log` holds no new commit

### Requirement: The delete leaves other repos and the guard line
Setup SHALL NOT change the workflow list of the global OpenSpec config to delete a skill, and SHALL keep the guard line of the build in the repo guide as the backup.

#### Scenario: Other repos stay as they are
- **WHEN** setup has run in one repo
- **THEN** the workflow list of the global OpenSpec config is the one it was before setup, apart from the two profile lines that setup asks for
