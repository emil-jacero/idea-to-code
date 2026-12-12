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

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| When is a tracking item written? | At the end of a run of the workspace, only after the owner approves the list of repos | rule |
| How does the change of each repo name its tracking item? | Its proposal and its pull request carry a Part of line with the item | rule |
| How does the Plannotator Board show a tracking item? | Each item is one initiative, and the card of each repo run sits in it | rule |
| Where can a tracking item live: only as an issue on the git host, or also as a file in a folder? | Issues only | owner |
| Who ticks a repo line when its pull request merges, now that you merge every pull request? | I will or i ask the agent. | owner |
| How does a session learn the open tracking items when it starts? | Isn't it simplest if the user tells it or tells it to read them? | owner |
| What happens when an item in a public tracker would name a private repo? | No check: the agent takes care | owner |
| What does a repo set up on its own do with its tracker key? | A run in a repo joins an open item (its Part of line, the link and the tick); only a run of the workspace creates an item | owner |
| Who writes the text of a tracking item? | No script: the agent writes the item with gh, by the form and the steps in one skill file, and reads the body before each edit of one line | agent |
| What form does a tracking item take? | The same text with no State line: an issue with a title, one to three sentences of why, the checklist of repos in merge order and the Not affected list | agent |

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

### How does a session learn the open tracking items when it starts?

> Isn't it simplest if the user tells it or tells it to read them?

**Why:** Simplest if the user tells it or tells it to read them

**Not chosen:**

- The Idea phase started in a workspace lists them first, as a step of its start: A session that does not start the Idea phase sees no list
- A start hook of the plugin in Claude Code lists them, and the Idea phase does too: Two places to build and test; a host call at each session start in a workspace
- A start hook of the plugin only: agy never sees the list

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

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| The block workspace names the OpenSpec store and the tracker | public-contract | workspace.tracker is a key of i2c.yaml that every workspace file and the check script rely on | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Where does a workspace name its tracker? | The key workspace.tracker, with kind issues and place, the same form as repo.tracker | rule |
| How does the new key reach a file that is set up? | Config version 6: a step of migrate_config.py, a section of MIGRATE.md and a record under maintainer/fixtures/setup-version/6 | rule |
| Where do the form of an item and its gh steps stand? | One new file, skills/grilling/TRACKING.md, beside WORKSPACE.md, that the routing, the track question of the Idea phase and the pr skill point at | agent |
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
| Where do the tests of the tracking item text go? | The text of skills/grilling/TRACKING.md, read by a text test: catches the form, issues only, the find command, the owner's approval before the write, the link, the tick and close only when asked, and no State line; misses a live run against the git host, which is not proven by a test; outside systems none | agent |
| Where do the tests of the routing from a workspace go? | The text of skills/grilling/WORKSPACE.md, read by maintainer/test_workspace_routing.py: catches the item written after the owner's approval when workspace.tracker exists, the ending of today without it, and the Board initiative; misses a live session; outside systems none | rule |
| Where do the tests of the Idea phase in a repo go? | The text of skills/idea/SKILL.md and its write stage files, read by maintainer/test_idea_skill.py: catches that the track question with repo.tracker joins an open item and creates none, and the Part of line of the proposal; misses a live run; outside systems none | agent |
| Where do the tests of the pr skill go? | The text of skills/pr/SKILL.md, read by a text test: catches the Part of line in the body and the link written to the item at the draft; misses a live pull request; outside systems none | agent |
| Where do the tests of the Board initiative go? | The text of skills/inbox/SKILL.md, read by maintainer/test_inbox_skill.py: catches that a run of the workspace makes one initiative per item and a repo run's card names it; misses the live Board; outside systems none | agent |
| Where do the tests of the reference documents go? | The docs pass and maintainer/test_reference_docs.py: catches broken links and the presence of the tracking section; misses whether each sentence is true, which verify reads; outside systems none | rule |
| Gap: which seam proves that the agent's gh commands write the item on the host as the form says? | None: the behaviour is not proven by a test; the text test checks the commands and the form that TRACKING.md gives, and the first real item is the proof | agent |

### Where does a workspace name its tracker?

> The key workspace.tracker, with kind issues and place, the same form as repo.tracker

**Why:** Section 3 of the settled design; issues only by the owner's answer

---

### How does the new key reach a file that is set up?

> Config version 6: a step of migrate_config.py, a section of MIGRATE.md and a record under maintainer/fixtures/setup-version/6

**Why:** The repo guide: a change of a key of i2c.yaml raises the version with these three parts; version 5 is the Build change's

---

### Where do the form of an item and its gh steps stand?

> One new file, skills/grilling/TRACKING.md, beside WORKSPACE.md, that the routing, the track question of the Idea phase and the pr skill point at

**Why:** Three readers, in a workspace and in a repo, point at one text, as WORKSPACE.md and RUN.md are pointed at today

**Not chosen:**

- Inside WORKSPACE.md: A repo run that joins an item never reads WORKSPACE.md, which is for a session in a workspace
- A new skill: A skill of its own adds a name to the list of skills for a text that three places only point at

---

### How does the agent find the open tracking items when the owner asks?

> It lists the open issues of the tracker place whose body holds the heading Repos, in merge order, with gh issue list and a search

**Why:** The heading is part of the form, so every item carries it with no other write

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

### Where do the tests of the tracking item text go?

> The text of skills/grilling/TRACKING.md, read by a text test: catches the form, issues only, the find command, the owner's approval before the write, the link, the tick and close only when asked, and no State line; misses a live run against the git host, which is not proven by a test; outside systems none

**Why:** The repo tests skill text with text tests and runs no network in its suite

**Not chosen:**

- A live run of gh against a test repo on the host: It needs a repo on the host and network in the suite, and the owner asked for no scripts now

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

---

### Gap: which seam proves that the agent's gh commands write the item on the host as the form says?

> None: the behaviour is not proven by a test; the text test checks the commands and the form that TRACKING.md gives, and the first real item is the proof

**Why:** No code of the change runs gh: an agent runs the commands that the text gives, and the suite runs no agent

**Not chosen:**

- A new row: a fake gh on the PATH that records its calls: It would test the agent's reading of the text, which no test can run, and adds a fake for commands that the text only names

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| What sections does TRACKING.md hold, and which gh commands does it give? | The item (the form), Find the open items (gh issue list --repo <place> --state open --search with the heading in:body), Write an item (gh issue create --repo <place> --title --body-file), Join an item (the Part of line and the link, by gh issue view and gh issue edit --body-file), Tick and close (gh pr view --json state, gh issue edit, gh issue close) | agent |
| What form does a repo line of the item take? | - [ ] <repo>: <what changes there> · change <name> · <pull request link>, the change and the link added when they are known | rule |
| Where does the Part of line stand? | The last line of the Why section of proposal.md, and the last line of the pull request body before a squash footer, as Part of <item URL> | agent |
| How does the check script check workspace.tracker? | With the same check as repo.tracker: a mapping of kind and place, kind issues only, both required; the findings name workspace.tracker.kind and workspace.tracker.place | agent |
| What does the step to version 6 of the migration program do? | It changes no key: the state of the file stays, and its version becomes 6, as the step to version 4 does | rule |
| What does setup ask for the tracker in a workspace, and what does it recommend? | A fourth question in a workspace: the place of the issues as owner/repo, or none, which writes no key; it recommends the place that the repo.tracker of the child repos names when they all name one place, else none. In a repo below a workspace whose file names workspace.tracker, the question on repo.tracker recommends that place | agent |
| How does a repo run learn the item it belongs to? | Each idea line that a run of the workspace ends with names the item: <repo>: <idea> · Part of <item URL>; the Idea phase in the repo takes the URL from its input | agent |
| What does the track question ask in a repo whose file holds repo.tracker? | Whether the work is part of an open tracking item; the owner names it or asks the agent to read the open items of the place; on a yes the change takes the Part of line and the link; the question offers no new item | agent |

### What sections does TRACKING.md hold, and which gh commands does it give?

> The item (the form), Find the open items (gh issue list --repo <place> --state open --search with the heading in:body), Write an item (gh issue create --repo <place> --title --body-file), Join an item (the Part of line and the link, by gh issue view and gh issue edit --body-file), Tick and close (gh pr view --json state, gh issue edit, gh issue close)

**Why:** One section per moment of the life of an item, so the routing, the Idea phase and the pr skill each name the section they need

**Not chosen:**

- One section with every command in a list: Each reader points at the one step it needs; a list makes each reader read every step

---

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

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Five slices with the key and version 6 first: S1 a workspace names its tracker at version 6 (the key, the step, the guide section, the record, the example files); S2 a run of the workspace writes a tracking item; S3 setup asks for the tracker; S4 a repo run joins an item; S5 the tick, the close and the Board initiative | agent |

### How is the change cut into slices?

> Five slices with the key and version 6 first: S1 a workspace names its tracker at version 6 (the key, the step, the guide section, the record, the example files); S2 a run of the workspace writes a tracking item; S3 setup asks for the tracker; S4 a repo run joins an item; S5 the tick, the close and the Board initiative

**Why:** A slice must leave the tests green, and the record test ties a new key to its version

**Not chosen:**

- Five slices: S1 a run of the workspace writes a tracking item; S2 the migration to version 6; S3 setup asks for the tracker; S4 a repo run joins an item; S5 the tick, the close and the Board initiative: The record of the current version must hold each key that the check script accepts, so a new key without version 6 fails maintainer/test_setup_version.py
