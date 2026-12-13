# workspace-routing Specification

## Purpose

Where the work goes when a step command starts in a workspace, a folder that holds the checkouts of several repos: into one child repo, into the OpenSpec store of the workspace, or into a run of the workspace, and what such a run writes.

## Requirements

### Requirement: A step command started in a workspace names where the work goes
When a session starts the Idea phase, the build or verify in a folder whose `i2c.yaml` holds the block `workspace`, the step command SHALL name where the work goes before the checks of its start and before any other write. It SHALL run those checks and every git and file command in the repo of the work. It SHALL ask the owner one question when the place is unclear. The rules SHALL stand in one file of the grilling skill.

#### Scenario: The build started in a workspace
- **WHEN** the owner starts the build of a change in a workspace folder, and one child repo holds that change
- **THEN** the build names that repo, and runs the check script, the commands and the commits from its root

#### Scenario: A plain folder
- **WHEN** the owner starts the Idea phase in a workspace folder that is no git repo
- **THEN** the Idea phase names the place of the work before it runs a git command

#### Scenario: The place is unclear
- **WHEN** the idea fits two child repos equally
- **THEN** the session asks the owner one question that names both, before any write

### Requirement: The Idea phase sorts an idea that starts in a workspace
Started in a workspace, the Idea phase SHALL sort the idea into one of three places. An enhancement, a major feature of several repos, SHALL go to the OpenSpec store that `workspace.openspec_store` names. One change in one repo SHALL go to that repo, where the Idea phase runs with the repo's own `i2c.yaml`. Work of several repos that is no enhancement SHALL become one run of the workspace. With no `workspace.openspec_store`, the sort SHALL offer no store.

#### Scenario: One change in one repo
- **WHEN** the owner starts the Idea phase in a workspace with an idea that changes one child repo
- **THEN** the run is a run of that repo, with its run folder and its config, and its change folder is written in that repo

#### Scenario: An enhancement
- **WHEN** the idea is a major feature of several repos, and the workspace file holds `workspace.openspec_store: platform-enhancements`
- **THEN** the session names the store `platform-enhancements` as the place of the work

#### Scenario: No store named
- **WHEN** the workspace file names no OpenSpec store
- **THEN** the sort names no store as a place

### Requirement: A run of the workspace holds the Idea phase of work of several repos
Work of several repos that is no enhancement SHALL get one run of the workspace, with its own run folder, ledger and thread. Its Idea phase SHALL grill only what spans the repos: the intent, the repos, their order and what passes between them. It SHALL write no change folder and no file of a repo. It SHALL end with the repos in merge order and one idea line for each. Each line SHALL start the Idea phase of one change in its repo, one run at a time, in that order.

#### Scenario: Work of two repos
- **WHEN** the owner starts the Idea phase in a workspace with work that changes two child repos and is no enhancement
- **THEN** the run of the workspace ends with two lines, each naming one repo and its idea, in merge order
- **AND** no change folder is written by that run

#### Scenario: The repos run one at a time
- **WHEN** the run of the workspace has ended with two lines
- **THEN** the session names the first line as the next run, and starts no run of the second repo before the first change has ended

### Requirement: The flow writes nothing into a workspace repo
A workspace SHALL store no term and no decision. No skill of a run SHALL write or commit a file into a workspace folder, apart from the run folder of a run of the workspace, which stands outside it. Setup SHALL be the only writer of the files of a workspace, and the owner SHALL commit them.

#### Scenario: A term settled in a run of the workspace
- **WHEN** the grill of a run of the workspace settles a term that two repos use
- **THEN** the session writes nothing into the workspace, and names the term for the glossary of each repo that uses it

### Requirement: A run of the workspace writes a tracking item when the workspace names a tracker
When the workspace file names `workspace.tracker`, a run of the workspace SHALL show the owner the list of repos in merge order, and SHALL write one tracking item in the place of the tracker only after the owner approves that list. Each idea line that the run ends with SHALL then end with `Part of <item URL>`. With no `workspace.tracker`, the run SHALL write no item and SHALL end as before, with the idea lines in the thread.

#### Scenario: A workspace with a tracker
- **WHEN** a run of the workspace ends in a workspace whose file names `workspace.tracker`, and the owner approves the list of repos
- **THEN** the session writes one tracking item in the place of the tracker, and each idea line ends with `Part of` and the link of the item

#### Scenario: No approval of the list
- **WHEN** the owner has not approved the list of repos
- **THEN** the session writes no tracking item

#### Scenario: A workspace with no tracker
- **WHEN** a run of the workspace ends in a workspace whose file names no `workspace.tracker`
- **THEN** the run ends with the idea lines in the thread and writes no item
