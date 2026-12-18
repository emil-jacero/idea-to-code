## MODIFIED Requirements

### Requirement: A run of the workspace holds the Idea phase of work of several repos
Work of several repos that is no enhancement SHALL get one run of the workspace, with its own run folder, log and thread. Its Idea phase SHALL grill only what spans the repos: the intent, the repos, their order and what passes between them. It SHALL write no change folder and no file of a repo. It SHALL end with the repos in merge order and one idea line for each. Each line SHALL start the Idea phase of one change in its repo, one run at a time, in that order.

#### Scenario: Work of two repos
- **WHEN** the owner starts the Idea phase in a workspace with work that changes two child repos and is no enhancement
- **THEN** the run of the workspace ends with two lines, each naming one repo and its idea, in merge order
- **AND** no change folder is written by that run

#### Scenario: The repos run one at a time
- **WHEN** the run of the workspace has ended with two lines
- **THEN** the session names the first line as the next run, and starts no run of the second repo before the first change has ended
