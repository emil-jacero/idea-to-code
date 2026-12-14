# pull-request Specification

## Purpose

Defines how a pull request of a run shows where it belongs: the box at the top of its body that names the thread of the run and, for a run cut into several changes, the part, from the draft to Ship.

## Requirements

### Requirement: A pull request of a run names its thread at the top
The body of each pull request of a run SHALL start with a GitHub note box: a quote whose first line is `[!NOTE]`. Nothing SHALL stand above the box. The box SHALL name the thread of the run as `**Thread:** <thread name>`. With Plannotator off, the run has no thread, and the box SHALL name the run as `**Run:** <run name>` instead. The session SHALL take the box from the ledger tool, and SHALL NOT write it by hand.

#### Scenario: The draft of a run with a thread
- **WHEN** the session opens the draft pull request of a run whose thread is `PR Rewrite`
- **THEN** the body starts with `> [!NOTE]` and the next line is `> **Thread:** PR Rewrite`

#### Scenario: Plannotator is off
- **WHEN** the session opens the draft pull request of the run `upload-retries` in a repo with `global.plannotator: off`
- **THEN** the body starts with the note box, and the box reads `**Run:** upload-retries`

#### Scenario: The box comes first
- **WHEN** a body of a run's pull request holds a Summary section
- **THEN** the note box stands above the Summary section, and no line stands above the box

### Requirement: A pull request of a part names its place
When the run was cut into several changes, the box of the pull request of each change SHALL also name its part on the same line: `**Part:** <number> of <total>`, and, from the second part on, `, after #<pull request of the part before>`. A pull request of a run that holds one change SHALL name no part.

#### Scenario: The fourth of six parts
- **WHEN** the session opens the draft pull request of the fourth of six parts, and the pull request of the third part is #58
- **THEN** the box reads `**Thread:** <thread name> · **Part:** 4 of 6, after #58`

#### Scenario: The first part
- **WHEN** the session opens the draft pull request of the first of six parts
- **THEN** the box reads `**Part:** 1 of 6`, with no `after`

#### Scenario: A run of one change
- **WHEN** the session opens the draft pull request of a run that holds one change
- **THEN** the box names the thread and no part

### Requirement: The box keeps its place at Ship and is not counted
At Ship, the session SHALL write the body for the built diff with the box first, as at the draft. The words of the box SHALL NOT count against the word cap of the body.

#### Scenario: Ship rewrites the body
- **WHEN** Ship updates the body of the draft for the built diff
- **THEN** the body still starts with the same box

#### Scenario: The word count
- **WHEN** the session counts the prose words of a body against the word cap
- **THEN** the words of the box are not counted
