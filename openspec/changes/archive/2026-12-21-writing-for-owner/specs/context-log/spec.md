# Spec Delta

## MODIFIED Requirements

### Requirement: The tree check accepts the context folder
The tree check of the repo, `maintainer/check_tree.py`, SHALL accept the folder `skills/context` beside the skill folders and the step commands. The folder holds the commands of the log, their library and the skill `idea-to-code:context`; it is no step command, and the check of the folder list (check 9) counts it among the folders under `skills/`, whose number the tree-check spec holds.

#### Scenario: The tree check accepts the context folder
- **WHEN** the tree check runs on a tree whose `skills/` holds the skill folders, the step commands, the setup command and `context`
- **THEN** check 9 finds no extra and no missing folder, and a tree with no `skills/context` fails it with `context` as missing
