# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### How does the agent find the open tracking items when the owner asks?

> It lists the open issues of the tracker place whose body holds the heading Repos, in merge order, with gh issue list and a search

**Doubt:** GitHub search may miss a new issue for a while, or match an issue that only quotes the heading, so the list can be short or long by one

### Who adds the pull request link to its repo line?

> The session that opens the draft pull request of a change that is part of an item, by the pr skill

**Doubt:** The draft opens at the plan gate, before the build, so a run that is parked or dropped leaves a link to a pull request that never merges

### Who makes the Board initiative of an item, and how does a repo run's card join it?

> The session of the run of the workspace makes it after the item is written, named by the item's title; each repo run names that initiative on its card, from the idea line that names the item

**Doubt:** An item whose title is edited later leaves its initiative under the old name, so a new repo card can land in a second initiative

### What does setup ask for the tracker in a workspace, and what does it recommend?

> A fourth question in a workspace: the place of the issues as owner/repo, or none, which writes no key; it recommends the place that the repo.tracker of the child repos names when they all name one place, else none. In a repo below a workspace whose file names workspace.tracker, the question on repo.tracker recommends that place

**Doubt:** Child repos that each name another tracker give no recommendation, and a workspace may want the tracker of one child repo anyway

### What do the two files of the tracking skill hold, and which gh commands do they give?

> SKILL.md: Find the open items (gh issue list --repo <place> --state open --search with the heading in:body, json number, title, url, body), Read each item (the count of ticked lines, gh pr view <link> --json state for each linked pull request, a merged line that is not ticked), In a repo (only the items with a line of this repo), The pick (the first line in merge order that is not merged: the Idea phase in its repo with the line as the idea, or the build of its parked change; a merged line that is not ticked is offered for a tick first). ITEM.md: The item (the form), Write an item (gh issue create), Join an item (Part of and the link, gh issue view, gh issue edit --body-file), Tick and close (gh pr view --json state, gh issue edit, gh issue close)

**Doubt:** Two files of one skill can drift apart, so ITEM.md and SKILL.md may give the form of a line two ways

### How does the skill know the line of this repo, in a repo?

> A line whose repo name is the name of the folder of the repo's main checkout

**Doubt:** A clone in a folder of another name than the repo finds no item of its own

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| When is a tracking item written? | At the end of a run of the workspace, only after the owner approves the list of repos | rule |
| How does the change of each repo name its tracking item? | Its proposal and its pull request carry a Part of line with the item | rule |
| How does the Plannotator Board show a tracking item? | Each item is one initiative, and the card of each repo run sits in it | rule |
| Where can a tracking item live: only as an issue on the git host, or also as a file in a folder? | Issues only | owner |
| Who ticks a repo line when its pull request merges, now that you merge every pull request? | I will or i ask the agent. | owner |
| What happens when an item in a public tracker would name a private repo? | No check: the agent takes care | owner |
| What does a repo set up on its own do with its tracker key? | A run in a repo joins an open item (its Part of line, the link and the tick); only a run of the workspace creates an item | owner |
| Who writes the text of a tracking item? | No script: the agent writes the item with gh, by the form and the steps in one skill file, and reads the body before each edit of one line | agent |
| What form does a tracking item take? | The same text with no State line: an issue with a title, one to three sentences of why, the checklist of repos in merge order and the Not affected list | agent |
| How does a session learn the open tracking items? | A skill that the user invokes finds and reads all open tracking items, so that the user and the agent can choose one of them to work on | owner |
| What is the new skill called? | tracking | owner |
| What happens when you and the agent pick an item? | It starts the next step: the Idea phase in the repo of the first line with no change, with that line as the idea, or the build of a parked change | owner |
| Where does the skill work? | In a workspace and in a repo; in a repo it lists only the items that hold a line for that repo | owner |
| Does the skill read the state of each pull request of an item? | Yes: it reads the state of each linked pull request, shows a merged one that is not ticked, and offers to tick it | owner |

### When is a tracking item written?

> At the end of a run of the workspace, only after the owner approves the list of repos

**Why:** Section 5 of the settled design, step 3 of the life of an item

---

### How does the change of each repo name its tracking item?

> Its proposal and its pull request carry a Part of line with the item

**Why:** Section 5 of the settled design, step 4 of the life of an item

---

### How does the Plannotator Board show a tracking item?

> Each item is one initiative, and the card of each repo run sits in it

**Why:** Section 5 of the settled design

---

### Where can a tracking item live: only as an issue on the git host, or also as a file in a folder?

> Issues only

**Why:** recommendation: Your answer of 2026-12-11 named the store, a GitHub issue or nothing, and the shipped workspace rule forbids writes into a workspace folder

**Not chosen:**

- Issues, and files in a child repo, never in the workspace folder: The script must commit into another repo, and a commit rule is needed for that
- Issues, and files anywhere, the workspace folder included: It breaks the shipped rule that no run writes into a workspace folder, and needs a spec change

---

### Who ticks a repo line when its pull request merges, now that you merge every pull request?

> I will or i ask the agent.

**Why:** I don't want to complicate things with scripts right now

**Not chosen:**

- The script reads the state of each linked pull request on the host, and ticks each merged one, whenever it reads the item: Each read of the item asks the host for the state of each pull request: a few calls of gh
- The session of the next repo run ticks the line of the run before it, at its start: The last repo's line is never ticked, and the item never closes on its own
- You tick and close the item by hand: The item goes stale when you forget

---

### What happens when an item in a public tracker would name a private repo?

> No check: the agent takes care

**Why:** id rather keep it simple for now

**Not chosen:**

- The script checks the visibility of each repo, and stops and asks you before it writes a private name into a public tracker: One question more in a run that names a private repo
- The script never writes a private name there: the line says a private repo, and the name stays in the run: The public item says less, and two private repos read alike

---

### What does a repo set up on its own do with its tracker key?

> A run in a repo joins an open item (its Part of line, the link and the tick); only a run of the workspace creates an item

**Why:** recommendation: It keeps each repo standing alone, as you asked on 2026-12-11, without moving the planning run into every repo. My judgement

**Not chosen:**

- A run in a repo can also create an item, for work of one repo bigger than one change: The repo's Idea phase needs the planning run of the workspace too: a larger change
- The repo key stays as it is: only the words of the track question: A change in a repo that a workspace item tracks gets no Part of line from a lone clone

---

### Who writes the text of a tracking item?

> No script: the agent writes the item with gh, by the form and the steps in one skill file, and reads the body before each edit of one line

**Why:** The owner's note: I don't want to complicate things with scripts right now

**Not chosen:**

- One script creates an item, lists the open items and does every write: The owner does not want scripts now (answer on the tick)

---

### What form does a tracking item take?

> The same text with no State line: an issue with a title, one to three sentences of why, the checklist of repos in merge order and the Not affected list

**Why:** The owner chose issues only, so the issue's own state says it

**Not chosen:**

- One text with a title, a State line, one to three sentences of why, a checklist of repos in merge order with what changes, the change and the pull request, and a Not affected list: The owner chose issues only, and a State line repeats the issue's state and can disagree with it

---

### How does a session learn the open tracking items?

> A skill that the user invokes finds and reads all open tracking items, so that the user and the agent can choose one of them to work on

**Why:** Actually i want to go back to design. I want to add new skill that the user can invoke which will find and read all open tracking issue so the user and agent can choose to work on one of them.

**Not chosen:**

- The owner names the item, or tells the agent to read the open items: The user must know the item or say how to find it each time

---

### What is the new skill called?

> tracking

**Why:** recommendation: The word tracking item names the thing it reads; my judgement

**Not chosen:**

- pick: Does not say what is picked
- items: Items of what is unclear among the other skills

---

### What happens when you and the agent pick an item?

> It starts the next step: the Idea phase in the repo of the first line with no change, with that line as the idea, or the build of a parked change

**Why:** recommendation: You asked for a skill that lets you and the agent choose one to work on, and the autonomy of this repo is run; my judgement

**Not chosen:**

- It names the next repo line and the command to run there, and starts nothing: One more step for you after each pick

---

### Where does the skill work?

> In a workspace and in a repo; in a repo it lists only the items that hold a line for that repo

**Why:** recommendation: You asked that each repo stand alone (2026-12-11), and a repo run may join an item

**Not chosen:**

- Only in a workspace: A developer of one repo cannot find the item that names it

---

### Does the skill read the state of each pull request of an item?

> Yes: it reads the state of each linked pull request, shows a merged one that is not ticked, and offers to tick it

**Why:** recommendation: It writes nothing by itself, so your rule that you start each tick holds; my judgement

**Not chosen:**

- No: it counts the ticked lines only: The list can say 2 of 5 when 3 merged

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| The block workspace names the OpenSpec store and the tracker | public-contract | workspace.tracker is a key of i2c.yaml that every workspace file and the check script rely on | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Where does a workspace name its tracker? | The key workspace.tracker, with kind issues and place, the same form as repo.tracker | rule |
| How does the new key reach a file that is set up? | Config version 6: a step of migrate_config.py, a section of MIGRATE.md and a record under maintainer/fixtures/setup-version/6 | rule |
| How does the agent find the open tracking items when the owner asks? | It lists the open issues of the tracker place whose body holds the heading Repos, in merge order, with gh issue list and a search | agent |
| Who adds the pull request link to its repo line? | The session that opens the draft pull request of a change that is part of an item, by the pr skill | agent |
| When does the agent tick a line or close an item? | Only when the owner asks; it reads the item and the pull request state first, ticks a merged line, and closes the item after the last tick | agent |
| What does a run of the workspace end with when the workspace names no tracker? | As today: the repos in merge order and one idea line each, in the thread, and no item | rule |
| Who makes the Board initiative of an item, and how does a repo run's card join it? | The session of the run of the workspace makes it after the item is written, named by the item's title; each repo run names that initiative on its card, from the idea line that names the item | agent |
| Does the form keep its State line? | No: an issue has its own state, open or closed | agent |
| Where do the tests of the check script go? | The command line of skills/setup/check_config.py on fixture folders: catches the exit code and each finding on workspace.tracker and on version 6; misses what a skill does with the value; outside systems none | rule |
| Where do the tests of the migration program go? | The command line of skills/setup/migrate_config.py on temporary copies of fixture folders: catches the step to version 6 and that it moves no key; misses whether the session runs it; the file system is real, in a temporary folder | rule |
| Where do the tests of the setup skill go? | The text of skills/setup/SKILL.md and CONFIG.md, read by the text tests: catches the sixth question of a workspace, the key it writes, and the tracker recommended in a repo below a workspace; misses what a session does with the text; outside systems none | rule |
| Where do the tests of the migration guide go? | The text of skills/setup/MIGRATE.md, read by maintainer/test_migrate_guide.py: catches the section of version 6; misses what a session does with it; outside systems none | rule |
| Where do the tests of the routing from a workspace go? | The text of skills/grilling/WORKSPACE.md, read by maintainer/test_workspace_routing.py: catches the item written after the owner's approval when workspace.tracker exists, the ending of today without it, and the Board initiative; misses a live session; outside systems none | rule |
| Where do the tests of the Idea phase in a repo go? | The text of skills/idea/SKILL.md and its write stage files, read by maintainer/test_idea_skill.py: catches that the track question with repo.tracker joins an open item and creates none, and the Part of line of the proposal; misses a live run; outside systems none | agent |
| Where do the tests of the pr skill go? | The text of skills/pr/SKILL.md, read by a text test: catches the Part of line in the body and the link written to the item at the draft; misses a live pull request; outside systems none | agent |
| Where do the tests of the Board initiative go? | The text of skills/inbox/SKILL.md, read by maintainer/test_inbox_skill.py: catches that a run of the workspace makes one initiative per item and a repo run's card names it; misses the live Board; outside systems none | agent |
| Where do the tests of the reference documents go? | The docs pass and maintainer/test_reference_docs.py: catches broken links and the presence of the tracking section; misses whether each sentence is true, which verify reads; outside systems none | rule |
| Gap: which seam proves that the agent's gh commands write the item on the host as the form says? | None: the behaviour is not proven by a test; the text test checks the commands and the form that TRACKING.md gives, and the first real item is the proof | agent |
| Is the tracking skill a step command or a skill of its own? | A skill of its own, /idea-to-code:tracking, with a row in the table of method skills of the README, which then counts sixteen, and a name in the skill list of maintainer/check_tree.py | agent |
| Where do the form of an item and its gh steps stand? | In the new tracking skill: skills/tracking/SKILL.md lists, reads and hands over, and skills/tracking/ITEM.md holds the form and the steps write, join, tick and close; the routing, the track question and the pr skill point at ITEM.md | agent |
| Where do the tests of the tracking skill and its item text go? | The text of skills/tracking/SKILL.md and skills/tracking/ITEM.md, read by a new maintainer/test_tracking_skill.py: catches the form, issues only, no state line, the gh command of each step, the read before an edit, the list and its filter in a repo, the merged line that is not ticked, the hand-over of a pick, and the tick and the close only on the owner's yes; misses a live run against the git host, which is not proven by a test; outside systems none | agent |

### Where does a workspace name its tracker?

> The key workspace.tracker, with kind issues and place, the same form as repo.tracker

**Why:** Section 3 of the settled design; issues only by the owner's answer

---

### How does the new key reach a file that is set up?

> Config version 6: a step of migrate_config.py, a section of MIGRATE.md and a record under maintainer/fixtures/setup-version/6

**Why:** The repo guide: a change of a key of i2c.yaml raises the version with these three parts; version 5 is the Build change's

---

### How does the agent find the open tracking items when the owner asks?

> It lists the open issues of the tracker place whose body holds the heading Repos, in merge order, with gh issue list and a search

**Why:** The heading is part of the form, so every item carries it with no other write

**Kept:** The new skill finds the open items the same way: open issues of the tracker place whose body holds the heading Repos, in merge order

**Not chosen:**

- Each item carries a label, and the agent lists the issues of that label: A label must exist on the host first, which is one more write to the tracker repo

---

### Who adds the pull request link to its repo line?

> The session that opens the draft pull request of a change that is part of an item, by the pr skill

**Why:** Section 5 of the settled design names the link write when a pull request opens; the owner's answer covers only the tick

**Not chosen:**

- The owner, by hand: The owner asked to tick by hand, not to link; a link is known only to the session that opens the draft

---

### When does the agent tick a line or close an item?

> Only when the owner asks; it reads the item and the pull request state first, ticks a merged line, and closes the item after the last tick

**Why:** The owner's answer on the tick

**Not chosen:**

- At each read of the item: The owner answered that the owner ticks, or asks the agent

---

### What does a run of the workspace end with when the workspace names no tracker?

> As today: the repos in merge order and one idea line each, in the thread, and no item

**Why:** A key that names a place is the switch of its part; an absent key means none

---

### Who makes the Board initiative of an item, and how does a repo run's card join it?

> The session of the run of the workspace makes it after the item is written, named by the item's title; each repo run names that initiative on its card, from the idea line that names the item

**Why:** Section 5 of the settled design; the card tool takes an initiative by name

**Not chosen:**

- Each repo run makes the initiative when it is missing: Two runs could spell the name two ways and make two initiatives

---

### Does the form keep its State line?

> No: an issue has its own state, open or closed

**Why:** The State line was for a file, which the owner's answer removed

**Not chosen:**

- Yes, as the design wrote it: With issues only, the line repeats the issue's state and can disagree with it

---

### Where do the tests of the check script go?

> The command line of skills/setup/check_config.py on fixture folders: catches the exit code and each finding on workspace.tracker and on version 6; misses what a skill does with the value; outside systems none

**Why:** The repo tests the check script at its command line only, as the seam map of the workspace change does

---

### Where do the tests of the migration program go?

> The command line of skills/setup/migrate_config.py on temporary copies of fixture folders: catches the step to version 6 and that it moves no key; misses whether the session runs it; the file system is real, in a temporary folder

**Why:** The repo tests the migration program at its command line only

---

### Where do the tests of the setup skill go?

> The text of skills/setup/SKILL.md and CONFIG.md, read by the text tests: catches the sixth question of a workspace, the key it writes, and the tracker recommended in a repo below a workspace; misses what a session does with the text; outside systems none

**Why:** The repo tests a skill through its text only

---

### Where do the tests of the migration guide go?

> The text of skills/setup/MIGRATE.md, read by maintainer/test_migrate_guide.py: catches the section of version 6; misses what a session does with it; outside systems none

**Why:** The repo tests the guide through its text only

---

### Where do the tests of the routing from a workspace go?

> The text of skills/grilling/WORKSPACE.md, read by maintainer/test_workspace_routing.py: catches the item written after the owner's approval when workspace.tracker exists, the ending of today without it, and the Board initiative; misses a live session; outside systems none

**Why:** The workspace change tested the routing at this text

---

### Where do the tests of the Idea phase in a repo go?

> The text of skills/idea/SKILL.md and its write stage files, read by maintainer/test_idea_skill.py: catches that the track question with repo.tracker joins an open item and creates none, and the Part of line of the proposal; misses a live run; outside systems none

**Why:** The repo tests the Idea phase through its text

---

### Where do the tests of the pr skill go?

> The text of skills/pr/SKILL.md, read by a text test: catches the Part of line in the body and the link written to the item at the draft; misses a live pull request; outside systems none

**Why:** The repo tests the pr skill through its text

---

### Where do the tests of the Board initiative go?

> The text of skills/inbox/SKILL.md, read by maintainer/test_inbox_skill.py: catches that a run of the workspace makes one initiative per item and a repo run's card names it; misses the live Board; outside systems none

**Why:** The repo tests the inbox skill through its text

---

### Where do the tests of the reference documents go?

> The docs pass and maintainer/test_reference_docs.py: catches broken links and the presence of the tracking section; misses whether each sentence is true, which verify reads; outside systems none

**Why:** The workspace change tested the reference at this seam

**Kept:** The reference documents keep their seam; only the file they link to moves

---

### Gap: which seam proves that the agent's gh commands write the item on the host as the form says?

> None: the behaviour is not proven by a test; the text test checks the commands and the form that TRACKING.md gives, and the first real item is the proof

**Why:** No code of the change runs gh: an agent runs the commands that the text gives, and the suite runs no agent

**Kept:** The live write is still run by an agent from the text, now ITEM.md, and the suite runs no agent

**Not chosen:**

- A new row: a fake gh on the PATH that records its calls: It would test the agent's reading of the text, which no test can run, and adds a fake for commands that the text only names

---

### Is the tracking skill a step command or a skill of its own?

> A skill of its own, /idea-to-code:tracking, with a row in the table of method skills of the README, which then counts sixteen, and a name in the skill list of maintainer/check_tree.py

**Why:** It reads items and hands over to the Idea phase or the build

**Not chosen:**

- A fourth step command beside idea, build and verify: The specs, the reference and the tree check name three step commands, one per phase; the skill starts no phase of its own, it hands over to one

---

### Where do the form of an item and its gh steps stand?

> In the new tracking skill: skills/tracking/SKILL.md lists, reads and hands over, and skills/tracking/ITEM.md holds the form and the steps write, join, tick and close; the routing, the track question and the pr skill point at ITEM.md

**Why:** The owner asked for a tracking skill, which is the natural home of the item

**Not chosen:**

- One new file, skills/grilling/TRACKING.md, beside WORKSPACE.md: The new skill would point into another skill's folder for its own thing

---

### Where do the tests of the tracking skill and its item text go?

> The text of skills/tracking/SKILL.md and skills/tracking/ITEM.md, read by a new maintainer/test_tracking_skill.py: catches the form, issues only, no state line, the gh command of each step, the read before an edit, the list and its filter in a repo, the merged line that is not ticked, the hand-over of a pick, and the tick and the close only on the owner's yes; misses a live run against the git host, which is not proven by a test; outside systems none

**Why:** The text moved into the tracking skill

**Not chosen:**

- The text of skills/grilling/TRACKING.md, read by a text test: The file no longer exists

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| What form does a repo line of the item take? | - [ ] <repo>: <what changes there> · change <name> · <pull request link>, the change and the link added when they are known | rule |
| Where does the Part of line stand? | The last line of the Why section of proposal.md, and the last line of the pull request body before a squash footer, as Part of <item URL> | agent |
| How does the check script check workspace.tracker? | With the same check as repo.tracker: a mapping of kind and place, kind issues only, both required; the findings name workspace.tracker.kind and workspace.tracker.place | agent |
| What does the step to version 6 of the migration program do? | It changes no key: the state of the file stays, and its version becomes 6, as the step to version 4 does | rule |
| What does setup ask for the tracker in a workspace, and what does it recommend? | A fourth question in a workspace: the place of the issues as owner/repo, or none, which writes no key; it recommends the place that the repo.tracker of the child repos names when they all name one place, else none. In a repo below a workspace whose file names workspace.tracker, the question on repo.tracker recommends that place | agent |
| How does a repo run learn the item it belongs to? | Each idea line that a run of the workspace ends with names the item: <repo>: <idea> · Part of <item URL>; the Idea phase in the repo takes the URL from its input | agent |
| What does the track question ask in a repo whose file holds repo.tracker? | Whether the work is part of an open tracking item; the owner names it or asks the agent to read the open items of the place; on a yes the change takes the Part of line and the link; the question offers no new item | agent |
| What do the two files of the tracking skill hold, and which gh commands do they give? | SKILL.md: Find the open items (gh issue list --repo <place> --state open --search with the heading in:body, json number, title, url, body), Read each item (the count of ticked lines, gh pr view <link> --json state for each linked pull request, a merged line that is not ticked), In a repo (only the items with a line of this repo), The pick (the first line in merge order that is not merged: the Idea phase in its repo with the line as the idea, or the build of its parked change; a merged line that is not ticked is offered for a tick first). ITEM.md: The item (the form), Write an item (gh issue create), Join an item (Part of and the link, gh issue view, gh issue edit --body-file), Tick and close (gh pr view --json state, gh issue edit, gh issue close) | agent |
| Which line of a picked item is the next work, and what does the pick start? | The first line in merge order whose pull request is not merged: with no change, the Idea phase in the repo of the line, with the line as the idea and its Part of; with a change and an open draft, /idea-to-code:build <change> in that repo; a merged line that is not ticked is first offered for a tick | agent |
| How does the skill know the line of this repo, in a repo? | A line whose repo name is the name of the folder of the repo's main checkout | agent |

### What form does a repo line of the item take?

> - [ ] <repo>: <what changes there> · change <name> · <pull request link>, the change and the link added when they are known

**Why:** Section 5 of the settled design

**Kept:** The repo line is the same with or without the State line

---

### Where does the Part of line stand?

> The last line of the Why section of proposal.md, and the last line of the pull request body before a squash footer, as Part of <item URL>

**Why:** The reference already says each repo pull request ends with the line; the squash footer must stay last under a breaking title

**Not chosen:**

- At the top of each: The top of a pull request body is the Summary of the pr skill, which says why; the line is a pointer, not a reason

---

### How does the check script check workspace.tracker?

> With the same check as repo.tracker: a mapping of kind and place, kind issues only, both required; the findings name workspace.tracker.kind and workspace.tracker.place

**Why:** The two keys have one form by the design

**Not chosen:**

- A check of its own: Two checks of one form drift apart

---

### What does the step to version 6 of the migration program do?

> It changes no key: the state of the file stays, and its version becomes 6, as the step to version 4 does

**Why:** The steps to versions 2, 3 and 4 add an optional key or none, and change no key

---

### What does setup ask for the tracker in a workspace, and what does it recommend?

> A fourth question in a workspace: the place of the issues as owner/repo, or none, which writes no key; it recommends the place that the repo.tracker of the child repos names when they all name one place, else none. In a repo below a workspace whose file names workspace.tracker, the question on repo.tracker recommends that place

**Why:** Section 6 of the settled design, as the store question of the workspace change does it

**Not chosen:**

- The same question with no recommendation: The grill form needs a recommendation, and the child repos often know the tracker already

---

### How does a repo run learn the item it belongs to?

> Each idea line that a run of the workspace ends with names the item: <repo>: <idea> · Part of <item URL>; the Idea phase in the repo takes the URL from its input

**Why:** The idea line already starts the repo run, so it carries the item with no extra read

**Not chosen:**

- The repo run lists the open items and picks one: The owner answered that the user names the item or asks to read them

---

### What does the track question ask in a repo whose file holds repo.tracker?

> Whether the work is part of an open tracking item; the owner names it or asks the agent to read the open items of the place; on a yes the change takes the Part of line and the link; the question offers no new item

**Why:** The owner's answers on the repo key and on the list

**Not chosen:**

- As today, with the words of repo.rules.own.tracking only: The owner answered that a run in a repo joins an open item

---

### What do the two files of the tracking skill hold, and which gh commands do they give?

> SKILL.md: Find the open items (gh issue list --repo <place> --state open --search with the heading in:body, json number, title, url, body), Read each item (the count of ticked lines, gh pr view <link> --json state for each linked pull request, a merged line that is not ticked), In a repo (only the items with a line of this repo), The pick (the first line in merge order that is not merged: the Idea phase in its repo with the line as the idea, or the build of its parked change; a merged line that is not ticked is offered for a tick first). ITEM.md: The item (the form), Write an item (gh issue create), Join an item (Part of and the link, gh issue view, gh issue edit --body-file), Tick and close (gh pr view --json state, gh issue edit, gh issue close)

**Why:** The skill now holds the list and the pick

**Not chosen:**

- TRACKING.md with five sections: The file no longer exists

---

### Which line of a picked item is the next work, and what does the pick start?

> The first line in merge order whose pull request is not merged: with no change, the Idea phase in the repo of the line, with the line as the idea and its Part of; with a change and an open draft, /idea-to-code:build <change> in that repo; a merged line that is not ticked is first offered for a tick

**Why:** The owner's answer on the pick, and the routing rule that the repos run one at a time in merge order

**Not chosen:**

- Any line that the owner names: The repos of an item run one at a time, in merge order, so the next line is fixed

---

### How does the skill know the line of this repo, in a repo?

> A line whose repo name is the name of the folder of the repo's main checkout

**Why:** The run of the workspace names each repo by its child folder

**Not chosen:**

- The name of the repo on the host, from gh repo view: One more call to the host, and the lines name repos as the workspace names its child folders

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Six slices: the five, with the skill folder of tracking made in S2 (SKILL.md with its name, ITEM.md, the tree check list, the README row), and S6 the tracking skill lists the open items and starts the next step | agent |
| The Build change merged at version 5 after this plan was written: how do the modified requirements of the migration and setup specs follow it? | Copy each modified requirement again from the main spec of version 5, raise each current version to 6, keep this the additions of this change, and modify the requirement of the fifth step too | agent |

### How is the change cut into slices?

> Six slices: the five, with the skill folder of tracking made in S2 (SKILL.md with its name, ITEM.md, the tree check list, the README row), and S6 the tracking skill lists the open items and starts the next step

**Why:** The owner added the tracking skill, and the tree check needs each skill folder listed with its SKILL.md

**Not chosen:**

- Five slices: S1 the key at version 6; S2 a run of the workspace writes an item; S3 setup asks for the tracker; S4 a repo run joins; S5 the tick, the close and the Board initiative: It has no slice for the skill that the owner added at the plan gate

---

### The Build change merged at version 5 after this plan was written: how do the modified requirements of the migration and setup specs follow it?

> Copy each modified requirement again from the main spec of version 5, raise each current version to 6, keep this the additions of this change, and modify the requirement of the fifth step too

**Why:** A modified requirement replaces the whole text at the archive, so it must start from the live text; the merge of the Build change made the copies stale, and nothing in the owner's answers changes

**Not chosen:**

- Keep the copies of version 4 and fix the main specs by hand at the archive: the archive would replace each requirement with the old copy and drop the scenarios of version 5 that the Build change added
