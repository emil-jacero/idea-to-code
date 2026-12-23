# commit Specification

## Purpose

Defines how the commit skill treats the length of a commit title and the grouping of changes into commits, so that neither stops a run for a question that the owner does not need to answer.

## Requirements

### Requirement: The length of a commit title is a guideline
The commit skill SHALL state the length of a title as a guideline: aim at a first line of 72 characters or fewer. It SHALL order no count of the characters, and it SHALL NOT stop, ask or refuse a commit for the length of a title. The default of the subject rule SHALL name no length.

#### Scenario: A title of 80 characters
- **WHEN** a session commits with a title of 80 characters that says what the commit does
- **THEN** the commit is made, and the session runs no character count and asks nothing

#### Scenario: The example config
- **WHEN** `examples/i2c.yaml` is read
- **THEN** the example value of `repo.rules.commit.subject` names no number of characters

### Requirement: The session groups unclear changes itself
When changes that the session made span several concerns and the grouping is unclear, the commit skill SHALL have the session group the related changes itself and say in its report how it grouped them. The skill SHALL ask the owner on a grouping only when files that the owner staged hold more than one unrelated concern.

#### Scenario: Unclear grouping of the session's own changes
- **WHEN** a session has edited five files for two concerns that touch one shared file
- **THEN** it makes the commits by its own grouping, names the grouping in its report and asks the owner nothing

#### Scenario: Files that the owner staged
- **WHEN** the owner staged files that hold two unrelated concerns and asks for a commit
- **THEN** the session asks once, before it touches the index, whether to make two commits or one commit as staged
