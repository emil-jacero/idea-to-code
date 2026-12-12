## ADDED Requirements

### Requirement: A tracking item is one issue of a set form
A tracking item SHALL be one issue in the place of the tracker, on the git host. Its body SHALL hold one to three sentences on what the work is and why, the section `## Repos, in merge order` with one checkbox line for each repo, and the section `## Not affected` with one line for each repo that the work leaves alone and its reason. The body SHALL hold no line of state. No file in a folder SHALL hold a tracking item.

#### Scenario: A new item of two repos
- **WHEN** the session writes an item for work that changes two repos and leaves a third alone
- **THEN** the body holds `## Repos, in merge order` with two unticked lines in merge order, each of the form `- [ ] <repo>: <what changes there>`, and `## Not affected` with one line for the third repo
- **AND** the body holds no line that starts with `State:`

#### Scenario: The text of the item
- **WHEN** the file of the grilling skill that holds the tracking item is read
- **THEN** it gives the form of the body, and names `gh issue create` with the place of the tracker as the way to write an item

### Requirement: No script and no hook writes a tracking item
The agent SHALL write, edit and close a tracking item with `gh`, by the steps of one file of the grilling skill. Before each edit of the body, it SHALL read the body of the issue, and it SHALL change one repo line only. No script and no hook of the plugin SHALL write an item.

#### Scenario: An edit of one line
- **WHEN** the agent adds a pull request link to the line of one repo
- **THEN** it reads the body with `gh issue view` first, and the body that it writes back differs from the read body in that line only

### Requirement: The agent lists the open items when the owner asks
No session SHALL list the open tracking items at its start. When the owner asks for the open items, the agent SHALL list the open issues of the place of the tracker whose body holds the heading `## Repos, in merge order`, each with its title, its link and its count of ticked lines, such as `2 of 5 repos merged`.

#### Scenario: The owner asks
- **WHEN** the owner asks the agent for the open tracking items, in a workspace whose file names a tracker
- **THEN** the agent lists the open issues of that place whose body holds `## Repos, in merge order`, each with its count of ticked lines

#### Scenario: A session starts
- **WHEN** a session starts in a workspace whose file names a tracker
- **THEN** no hook and no step of the start lists the tracking items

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
