# tracking-item Specification

## Purpose

The tracking item: one issue on the git host that names the repos of one piece of work of several repos in merge order. A run of the workspace writes it, a run in a repo joins it with a `Part of` line, the owner ticks and closes it, and the tracking skill lists the open items and starts the next step of a pick.

## Requirements

### Requirement: A tracking item is one issue of a set form
A tracking item SHALL be one issue in the place of the tracker, on the git host. Its body SHALL hold one to three sentences on what the work is and why, the section `## Repos, in merge order` with one checkbox line for each repo, and the section `## Not affected` with one line for each repo that the work leaves alone and its reason. The body SHALL hold no line of state. No file in a folder SHALL hold a tracking item.

#### Scenario: A new item of two repos
- **WHEN** the session writes an item for work that changes two repos and leaves a third alone
- **THEN** the body holds `## Repos, in merge order` with two unticked lines in merge order, each of the form `- [ ] <repo>: <what changes there>`, and `## Not affected` with one line for the third repo
- **AND** the body holds no line that starts with `State:`

#### Scenario: The text of the item
- **WHEN** the file `ITEM.md` of the tracking skill is read
- **THEN** it gives the form of the body, and names `gh issue create` with the place of the tracker as the way to write an item

### Requirement: No script and no hook writes a tracking item
The agent SHALL write, edit and close a tracking item with `gh`, by the steps of the file `ITEM.md` of the tracking skill. Before each edit of the body, it SHALL read the body of the issue, and it SHALL change one repo line only. No script and no hook of the plugin SHALL write an item.

#### Scenario: An edit of one line
- **WHEN** the agent adds a pull request link to the line of one repo
- **THEN** it reads the body with `gh issue view` first, and the body that it writes back differs from the read body in that line only

### Requirement: The tracking skill lists and reads the open items
The plugin SHALL hold the skill `tracking`, which the user invokes as `/idea-to-code:tracking`. It SHALL list the open issues of the tracker whose body holds the heading `## Repos, in merge order`, and show for each its title, its link, its count of ticked lines and each line whose pull request is merged and not ticked. The tracker SHALL be `workspace.tracker` in a workspace and `repo.tracker` in a repo. No session SHALL list the items at its start.

#### Scenario: The list in a workspace
- **WHEN** the user invokes `/idea-to-code:tracking` in a workspace whose file names a tracker
- **THEN** the skill lists the open issues of that place whose body holds `## Repos, in merge order`, each with its count of ticked lines

#### Scenario: The list in a repo
- **WHEN** the user invokes the skill in a repo whose file holds `repo.tracker`
- **THEN** the skill lists only the open items that hold a line of that repo

#### Scenario: A merged line that is not ticked
- **WHEN** the pull request of a line is merged and the line is not ticked
- **THEN** the skill shows that line as merged, and ticks it only on the owner's yes

#### Scenario: No tracker
- **WHEN** the user invokes the skill in a folder whose file names no tracker
- **THEN** the skill says that no tracker is named, and lists nothing

#### Scenario: A session starts
- **WHEN** a session starts in a workspace whose file names a tracker
- **THEN** no hook and no step of the start lists the tracking items

### Requirement: A pick of an item starts its next step
When the user and the agent pick an item, the tracking skill SHALL take the first line in merge order whose pull request is not merged, and SHALL start its next step in the repo of that line: the Idea phase, with the line as the idea and its `Part of` line, when the line names no change; the build of the change, when the line names a change whose draft pull request is open.

#### Scenario: A line with no change
- **WHEN** the user picks an item whose first line that is not merged names no change
- **THEN** the skill starts `/idea-to-code:idea` in the repo of that line, with the line as the idea and its `Part of` line

#### Scenario: A parked change
- **WHEN** the user picks an item whose first line that is not merged names a change with an open draft pull request
- **THEN** the skill starts `/idea-to-code:build <change>` in the repo of that line

### Requirement: A change of an item names it
A change that is part of a tracking item SHALL name the item in a `Part of <item URL>` line: the last line of the Why section of its proposal, and the last line of the body of its pull request, before a squash footer. When the session opens the draft pull request of such a change, it SHALL add the change name and the link of that pull request to the line of its repo in the item.

#### Scenario: The proposal of a change of an item
- **WHEN** the Idea phase writes a change whose idea names a tracking item
- **THEN** the Why section of its proposal ends with `Part of <item URL>`

#### Scenario: The draft of a change of an item
- **WHEN** the session opens the draft pull request of a change that is part of an item
- **THEN** the body of the pull request holds the `Part of` line, and the line of its repo in the item holds the change name and the link of the pull request

### Requirement: The owner starts each tick and the close
The agent SHALL tick a repo line only when the owner asks. Before the tick, it SHALL read the state of the pull request of that line, and SHALL tick only a merged one. When it has ticked the last line, it SHALL close the item. The owner MAY tick a line and close the item by hand.

#### Scenario: The owner asks for a tick of a merged pull request
- **WHEN** the owner asks the agent to tick the line of a repo whose pull request is merged
- **THEN** the agent ticks that line and changes no other line

#### Scenario: The pull request is still open
- **WHEN** the owner asks the agent to tick the line of a repo whose pull request is open
- **THEN** the agent ticks nothing and says that the pull request is not merged

#### Scenario: The last line
- **WHEN** the agent ticks the last unticked line of an item
- **THEN** it closes the issue

#### Scenario: No ask
- **WHEN** a pull request of a line merges and the owner asks nothing
- **THEN** no agent ticks the line

### Requirement: An item is one Board initiative
With Plannotator on, the session of the run of the workspace SHALL make one Board initiative, named by the title of the item, after it writes the item. The card of each repo run that is part of the item SHALL name that initiative.

#### Scenario: A run of the workspace writes an item
- **WHEN** a run of the workspace with Plannotator on writes a tracking item
- **THEN** the Board holds one initiative of the item's title

#### Scenario: A repo run of the item
- **WHEN** the Idea phase of a repo run whose idea names the item makes its Board card
- **THEN** the card names the initiative of the item
