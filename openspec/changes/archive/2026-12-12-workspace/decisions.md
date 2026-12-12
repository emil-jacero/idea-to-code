# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### Where does the Idea phase of work of several repos keep its run?

> A run of the workspace: its run folder is <home>/.i2c/runs/<the workspace path, / turned to ->/<name>, also in a plain folder, with its own ledger and thread; it writes no change folder, and it ends with the repos in order and one idea line for each, which starts each repo's own run

**Doubt:** The run folder of a workspace hangs on the path of the workspace folder, so a workspace that moves loses its runs.

### What does the cleanup list hold?

> Each item that setup writes into a repo and not into a workspace, where it stands: the block repo of i2c.yaml (each value printed as removed), the folder openspec, the folders openspec-* and the file .openspec-target under .agents/skills, the folders or links openspec-* under .claude/skills, and the build line and the verify line, word for word, in AGENTS.md and CLAUDE.md; a folder that the removal leaves empty goes too; nothing else

**Doubt:** An earlier release of setup may have written an item that the list does not name, such as a file of another harness, and the cleanup would leave it.

### What does the domain-modeling skill do with a decision that binds several repos, below a workspace that names a store?

> With no rule of the repo's own, it names the decision to the owner as an open next step to record in the OpenSpec store of the workspace, by its id; it writes nothing into the store and nothing into the workspace

**Doubt:** The owner's answer that the workspace store is the default may mean that the skill writes the decision into the store, not only names it.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| Does setup set up a workspace that is no git repo? | Yes, for routing and the Plannotator switch; a shared term or decision needs a git repo | rule |
| Where does work go when a session starts in a workspace? | An enhancement goes to the OpenSpec store; one change goes to its repo, where the step commands run with that repo's own i2c.yaml; build and verify name the repo of the change first and run in it | rule |
| What happens to a workspace that an earlier setup set up as a repo? | Setup converts it: it shows each key that it removes, and asks what becomes of the openspec folder, the store of the workspace or removed | rule |
| What does setup recommend in a repo below a workspace for the store? | The store of the workspace, as the value of the repo's own key, which the repo writes into its own file | rule |
| What does the Idea phase do with work of several repos that is no enhancement, before the tracking item exists? | One change per repo, one run at a time | owner |
| How does setup ask before it removes what an earlier setup wrote into a workspace? | One list of every file, folder and line, and one yes for the whole list | owner |
| What is a workspace for? | It routes work to a repo and names the plan of work that spans repos (the OpenSpec store, later a tracking item); it stores no term and no decision | owner |
| Where does a session in a repo below a workspace write a term or a decision that several repos share? | The places of the workspace are the default, and a repo's own rule on cross-repo decisions wins | owner |
| How is a shared term or decision committed in a workspace that is a git repo? | Neither: no term and no decision is stored in a workspace repo, so the flow commits nothing there | owner |
| Which shared places does the block workspace name, now that no decision is stored in a workspace repo? | Only the OpenSpec store: a shared term goes, like a decision, to the store, a tracking issue, or the glossary of each repo that uses it | owner |
| What does the mode --kind repo of the migration program do? | The mirror: it turns a workspace file into a repo file and removes what setup writes only into a workspace, the two sections of the workspace guide; setup then asks the questions of a repo | owner |
| What does setup ask and write in a workspace? | It names the kind of the folder first, asks three questions (Plannotator, the autonomy, the OpenSpec store), and writes i2c.yaml with global and workspace, the two sections of the guide, the CLAUDE.md line and the plugin in .claude/settings.json; it writes no repo key, no openspec folder, no build line and no verify line | agent |

### Does setup set up a workspace that is no git repo?

> Yes, for routing and the Plannotator switch; a shared term or decision needs a git repo

**Why:** The owner's answer of 2026-12-09, section 2 row 3 of the settled design, and the note that a workspace need not be a git repo.

**Not chosen:**

- No, a workspace must be a git repo: A workspace that is a plain folder stays without setup

---

### Where does work go when a session starts in a workspace?

> An enhancement goes to the OpenSpec store; one change goes to its repo, where the step commands run with that repo's own i2c.yaml; build and verify name the repo of the change first and run in it

**Why:** Section 4 of the settled design.

**Not chosen:**

- A change may be planned in the workspace and built in a child repo: The plan and the code stand in two repos, the gap that the design closes

---

### What happens to a workspace that an earlier setup set up as a repo?

> Setup converts it: it shows each key that it removes, and asks what becomes of the openspec folder, the store of the workspace or removed

**Why:** Section 6 of the settled design.

**Not chosen:**

- It stays a repo until the owner converts it by hand: The repo files stay, and the workspace keeps asking the questions of a repo

---

### What does setup recommend in a repo below a workspace for the store?

> The store of the workspace, as the value of the repo's own key, which the repo writes into its own file

**Why:** Section 6 of the settled design.

**Not chosen:**

- No recommendation: A lone clone of the repo would not know the store of its workspace

---

### What does the Idea phase do with work of several repos that is no enhancement, before the tracking item exists?

> One change per repo, one run at a time

**Why:** We can still let it create a single run/thread folder in <home>/.i2c that is used for the IDEA phase

**Not chosen:**

- The Idea phase stops and says that such work waits for the tracking item: Such work cannot start through the flow until change 3 is released
- It goes to the OpenSpec store as an entry, when the workspace names a store: It uses the store for work that is no enhancement, against the words of the design

---

### How does setup ask before it removes what an earlier setup wrote into a workspace?

> One list of every file, folder and line, and one yes for the whole list

**Why:** recommendation: It shows each item before the removal, at the cost of one answer. Removal of untracked files cannot be undone. Source: the inventory of the three workspaces.

**Not chosen:**

- One question for each item: About fifteen questions for one workspace
- No question: setup removes it and lists what it removed: An untracked file is lost for good when the list is wrong

---

### What is a workspace for?

> It routes work to a repo and names the plan of work that spans repos (the OpenSpec store, later a tracking item); it stores no term and no decision

**Why:** I don't think we should store decisions in workspace repos. It should always be either enhancement store, github issue or none. A shared term goes, like a decision, to the store, a tracking issue, or the glossary of each repo that uses it.

**Not chosen:**

- It routes work to a repo, holds the terms and decisions that several repos share, and holds the plan of work that spans repos: A private or local workspace hides a shared term or decision from the outside developers of a repo

---

### Where does a session in a repo below a workspace write a term or a decision that several repos share?

> The places of the workspace are the default, and a repo's own rule on cross-repo decisions wins

**Why:** recommendation: Your earlier answer, asked again because the answer above it changed: it still fits a workspace whose one shared place is the store.

**Not chosen:**

- Setup writes into each repo's file a rule that names the workspace store: The same place is written in each repo, and goes stale when the workspace changes its store
- The places of the workspace always win: A repo's own rule on cross-repo decisions is silently ignored below a workspace

---

### How is a shared term or decision committed in a workspace that is a git repo?

> Neither: no term and no decision is stored in a workspace repo, so the flow commits nothing there

**Why:** recommendation: Your earlier answer, asked again because the answer above it changed.

**Not chosen:**

- The session commits it in the workspace with the defaults of the commit skill, and pushes nothing: A commit in a repo other than the one the run works in
- The session writes the file, leaves it uncommitted, and names it to you: An uncommitted file in a folder that nobody reviews is easy to forget
- The workspace file gets commit rules of its own: It undoes your comment that a workspace file holds no commit rule

---

### Which shared places does the block workspace name, now that no decision is stored in a workspace repo?

> Only the OpenSpec store: a shared term goes, like a decision, to the store, a tracking issue, or the glossary of each repo that uses it

**Why:** recommendation: Your earlier answer, asked again because the tool counted the answer above it as changed.

**Not chosen:**

- The store and a shared glossary; no decision folder: A private or local workspace hides the term from a repo's outside developers
- The store, and a shared glossary that must lie inside a child repo, such as the store repo: A term of the whole workspace lives in one child repo, and the other repos point into it

---

### What does the mode --kind repo of the migration program do?

> The mirror: it turns a workspace file into a repo file and removes what setup writes only into a workspace, the two sections of the workspace guide; setup then asks the questions of a repo

**Why:** recommendation: The mirror is the case that the kind question of setup can cause: a git repo with child repos is asked workspace or repo, and a wrong answer should be undone as safely as it was made. The cleanup of older releases has little to remove today. My judgement, not researched.

**Not chosen:**

- A cleanup of a repo: it lists what older releases left in a repo that the flow no longer uses, such as the seven unused OpenSpec skills, and removes it with --yes: Setup already deletes the unused OpenSpec skills at each run, so the list holds little today and must be kept up to date with each release
- Both: the mirror, and the cleanup of what older releases left: About twice the code and the tests of the mirror alone

---

### What does setup ask and write in a workspace?

> It names the kind of the folder first, asks three questions (Plannotator, the autonomy, the OpenSpec store), and writes i2c.yaml with global and workspace, the two sections of the guide, the CLAUDE.md line and the plugin in .claude/settings.json; it writes no repo key, no openspec folder, no build line and no verify line

**Why:** The design's five questions, less the two places that the owner's answer on the shared places removed: a workspace names only its OpenSpec store.

**Not chosen:**

- Five questions, with the glossary and the decision folder: It asks for two places that the owner removed from a workspace

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| The block workspace names the OpenSpec store | public-contract | The workspace file is a config file that other repos and sessions read, and its keys are checked by the check script. | agent |
| The step to version 4 | public-contract | Every repo and workspace that is set up migrates its i2c.yaml by this step. | agent |
| The program removes what an earlier setup wrote into a workspace | lost-data | The program deletes files that git may not hold, so a wrong item on the list loses the owner's work | agent |
| The cleanup waits for one yes | lost-data | Without the yes a run of the program removes files before the owner has seen the list | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| What are the parts of the change? | Seven parts: the check script (the workspace key and version 4), the migration program (the step to version 4 and the cleanup list), the setup skill (the kind of a folder, the path of a workspace, the conversion), the migration guide (the section of version 4), the routing of the step commands from a workspace with the run of a workspace, the domain-modeling skill (the store of the workspace for a cross-repo decision), and the reference documents | agent |
| Where does the Idea phase of work of several repos keep its run? | A run of the workspace: its run folder is <home>/.i2c/runs/<the workspace path, / turned to ->/<name>, also in a plain folder, with its own ledger and thread; it writes no change folder, and it ends with the repos in order and one idea line for each, which starts each repo's own run | agent |
| Which form does the key workspace.openspec_store take? | Text, the id of the store, the same form as repo.openspec_store | agent |
| Who finds and removes what an earlier setup wrote into a workspace? | A program: the migration program lists the items with --dry-run, and removes exactly that list when it runs with --yes | owner |
| Seam of the check script | The command line of check_config.py, run on fixture folders of a workspace file and a repo below it: catches the exit code and each finding on workspace.openspec_store and on version 4; misses what a skill does with the value; no outside system | agent |
| Seam of the migration program | The command line of migrate_config.py on temporary copies of fixture folders: catches the step to version 4, the list of --dry-run, that --yes removes exactly that list, the refusal of an openspec folder with a change or a spec, and that a second run finds nothing; misses whether the session shows the list and waits for the yes; the file system is the real thing in a temporary folder | agent |
| Seam of the setup skill | The text of skills/setup/SKILL.md and CONFIG.md, read by the text tests: catches that setup names the kind of a folder, runs in a plain folder, asks the five questions, writes the workspace files and no repo file, calls the cleanup with --dry-run and then --yes after one yes, and recommends the workspace store in a repo below; misses what a session does with the text; no outside system | agent |
| Seam of the migration guide | The text of skills/setup/MIGRATE.md, read by maintainer/test_migrate_guide.py: catches the section of version 4, its list of what an earlier setup wrote, and the order dry run, one yes, removal; misses what a session does with it | agent |
| Seam of the routing from a workspace | The text of the idea, build and verify skills and of RUN.md of the grilling skill, read by the text tests: catches that a step command started in a workspace sorts the work, names the repo and runs from its root, and that the run of a workspace has its run folder by the path rule and writes no change; misses a live session in a plain folder | agent |
| Seam of the domain-modeling skill | The text of skills/domain-modeling/SKILL.md, read by a text test: catches that a repo with no rule on cross-repo decisions offers the store of its workspace, and that a repo's own rule wins; misses a live capture | agent |
| Seam of the reference documents | The docs pass of the build and the reference tests (maintainer/test_reference_docs.py): catches broken links and the presence of the workspace section; misses whether each sentence is true, which verify reads | agent |

### What are the parts of the change?

> Seven parts: the check script (the workspace key and version 4), the migration program (the step to version 4 and the cleanup list), the setup skill (the kind of a folder, the path of a workspace, the conversion), the migration guide (the section of version 4), the routing of the step commands from a workspace with the run of a workspace, the domain-modeling skill (the store of the workspace for a cross-repo decision), and the reference documents

**Why:** Each part has one public interface that the kit already tests: a script's command line or the text of a skill. Source: maintainer/test_check_config.py, maintainer/test_migrate_config.py, the text tests of the skills.

**Not chosen:**

- One part per skill file that changes: Splits one behaviour, such as the cleanup, over several parts with no one place to test it

---

### Where does the Idea phase of work of several repos keep its run?

> A run of the workspace: its run folder is <home>/.i2c/runs/<the workspace path, / turned to ->/<name>, also in a plain folder, with its own ledger and thread; it writes no change folder, and it ends with the repos in order and one idea line for each, which starts each repo's own run

**Why:** The owner's note on the first card: one run folder and one thread under <home>/.i2c for the Idea phase of the whole. The path rule is the one of RUN.md, applied to a folder that may have no git.

**Not chosen:**

- In the run folder of the first repo of the list: The run of the whole work would hang off one repo, and the other repos' runs would not find it

---

### Which form does the key workspace.openspec_store take?

> Text, the id of the store, the same form as repo.openspec_store

**Why:** The skills name a store by its id with --store, and the runnable check showed that a child repo with an openspec folder of its own uses only --store. Source: evidence/03-store-at-workspace-root.

**Not chosen:**

- A block with the id and the path of the store: The path is already in OpenSpec's registry of stores, so the file would hold it twice

---

### Who finds and removes what an earlier setup wrote into a workspace?

> A program: the migration program lists the items with --dry-run, and removes exactly that list when it runs with --yes

**Why:** I believe we already have this program, but it may need expansion

**Not chosen:**

- The session: the guide lists the items, and the session finds, shows and removes them with plain commands: Misses: what the session removes in fact; a slip deletes an untracked file for good

---

### Seam of the check script

> The command line of check_config.py, run on fixture folders of a workspace file and a repo below it: catches the exit code and each finding on workspace.openspec_store and on version 4; misses what a skill does with the value; no outside system

**Why:** The kit tests the check script at its command line, in maintainer/test_check_config.py and maintainer/test_setup_version.py.

**Not chosen:**

- Calls of the functions inside the script: Misses the exit code and the words that setup and the step commands read

---

### Seam of the migration program

> The command line of migrate_config.py on temporary copies of fixture folders: catches the step to version 4, the list of --dry-run, that --yes removes exactly that list, the refusal of an openspec folder with a change or a spec, and that a second run finds nothing; misses whether the session shows the list and waits for the yes; the file system is the real thing in a temporary folder

**Why:** The kit tests the migration program at its command line on temporary copies, in maintainer/test_migrate_config.py. The cleanup is critical by lost data, so the test reads the files that remain.

**Not chosen:**

- Calls of the functions inside the program: Misses the exit codes and the files that the run leaves

---

### Seam of the setup skill

> The text of skills/setup/SKILL.md and CONFIG.md, read by the text tests: catches that setup names the kind of a folder, runs in a plain folder, asks the five questions, writes the workspace files and no repo file, calls the cleanup with --dry-run and then --yes after one yes, and recommends the workspace store in a repo below; misses what a session does with the text; no outside system

**Why:** The kit tests skill text with text tests, in maintainer/test_setup_choices.py, test_setup_stop.py and test_setup_version.py.

**Not chosen:**

- A run of setup by a session on a fixture workspace: A live run costs a session and its result varies from run to run

---

### Seam of the migration guide

> The text of skills/setup/MIGRATE.md, read by maintainer/test_migrate_guide.py: catches the section of version 4, its list of what an earlier setup wrote, and the order dry run, one yes, removal; misses what a session does with it

**Why:** The kit tests the guide with maintainer/test_migrate_guide.py.

**Not chosen:**

- No test of the guide: The section of version 4 could lose a step with no test that notices

---

### Seam of the routing from a workspace

> The text of the idea, build and verify skills and of RUN.md of the grilling skill, read by the text tests: catches that a step command started in a workspace sorts the work, names the repo and runs from its root, and that the run of a workspace has its run folder by the path rule and writes no change; misses a live session in a plain folder

**Why:** The kit tests skill text with text tests, in maintainer/test_idea_skill.py and test_ledger_skill.py.

**Not chosen:**

- A run of a step command by a session in a fixture workspace: A live run costs a session and its result varies from run to run

---

### Seam of the domain-modeling skill

> The text of skills/domain-modeling/SKILL.md, read by a text test: catches that a repo with no rule on cross-repo decisions offers the store of its workspace, and that a repo's own rule wins; misses a live capture

**Why:** The kit tests skill text with text tests.

**Not chosen:**

- No test: The default could fall back to today's words with no test that notices

---

### Seam of the reference documents

> The docs pass of the build and the reference tests (maintainer/test_reference_docs.py): catches broken links and the presence of the workspace section; misses whether each sentence is true, which verify reads

**Why:** The reference documents are checked by the docs pass and its tests, as in every change of the kit.

**Not chosen:**

- A text test for each sentence of the reference: It would pin prose that the docs writer must be free to word

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| How does a caller start the cleanup of a workspace? | A mode of migrate_config.py: --kind workspace makes the file a workspace file and lists the cleanup; --dry-run prints the moves and the list and writes nothing; without --yes and with a list that is not empty it exits 3 with the line needs: --yes and writes nothing; with --yes it writes the file and removes exactly the list; --keep-openspec leaves the openspec folder out of the list | agent |
| What does the cleanup list hold? | Each item that setup writes into a repo and not into a workspace, where it stands: the block repo of i2c.yaml (each value printed as removed), the folder openspec, the folders openspec-* and the file .openspec-target under .agents/skills, the folders or links openspec-* under .claude/skills, and the build line and the verify line, word for word, in AGENTS.md and CLAUDE.md; a folder that the removal leaves empty goes too; nothing else | agent |
| What does the cleanup do with an openspec folder that holds a change or a spec? | It refuses: exit 1, nothing written, the change or the spec named; setup then asks the owner to keep the folder as the store (--keep-openspec) or to move the work first | agent |
| What does the step to version 4 change in a file? | The number of the version only, in a repo file and in a workspace file; the cleanup runs only with --kind workspace | agent |
| Where do the rules of the routing from a workspace stand? | In one file of the grilling skill, WORKSPACE.md, beside RUN.md and AUTONOMY.md; the idea, build and verify skills point at it in their checks of the start | agent |
| How do the three step commands know that they started in a workspace? | The folder they start in holds an i2c.yaml with the block workspace; then the checks of the start run on the repo of the work, after the routing has named it, and never on the workspace folder | agent |
| Where does the text of the two sections of a workspace guide come from? | A file of the plugin, examples/workspace-guide.md, that setup fills and writes into the AGENTS.md of the workspace: the section Workspace with its table of repos and its routing, and a section that says the workspace stores no term and no decision and where each goes | agent |
| Which libraries does the change add? | None: the scripts use the standard library of Python and PyYAML, which the kit has | agent |
| Which config version does this change take, now that the merge of the wider research rule made version 3 current? | Version 4, as the owner set: the wider research rule took 3, and this change adds a key | rule |
| How does the check script hold the key workspace.openspec_store and version 4? | The block workspace accepts one key, openspec_store, as text; any other key fails and is named; the current version is 4, and a file of version 3 is behind and still works | agent |
| What does the domain-modeling skill do with a decision that binds several repos, below a workspace that names a store? | With no rule of the repo's own, it names the decision to the owner as an open next step to record in the OpenSpec store of the workspace, by its id; it writes nothing into the store and nothing into the workspace | agent |

### How does a caller start the cleanup of a workspace?

> A mode of migrate_config.py: --kind workspace makes the file a workspace file and lists the cleanup; --dry-run prints the moves and the list and writes nothing; without --yes and with a list that is not empty it exits 3 with the line needs: --yes and writes nothing; with --yes it writes the file and removes exactly the list; --keep-openspec leaves the openspec folder out of the list

**Why:** The owner's note on the cleanup card: the migration program exists and may need expansion. Exit 3 already means: a value is needed, and nothing is written. Source: skills/setup/MIGRATE.md, Run the program.

**Not chosen:**

- A new script of its own, cleanup_workspace.py: Two programs that read and write the same file, and setup must call both in order

---

### What does the cleanup list hold?

> Each item that setup writes into a repo and not into a workspace, where it stands: the block repo of i2c.yaml (each value printed as removed), the folder openspec, the folders openspec-* and the file .openspec-target under .agents/skills, the folders or links openspec-* under .claude/skills, and the build line and the verify line, word for word, in AGENTS.md and CLAUDE.md; a folder that the removal leaves empty goes too; nothing else

**Why:** Section 6 of the settled design names what setup writes in a workspace and what it does not; skills/setup/SKILL.md step 3 names what it writes in a repo; the inventory shows the one real case.

**Not chosen:**

- Every file that setup may have touched, the settings and the CLAUDE.md line included: It removes the plugin from .claude/settings.json and the line @AGENTS.md, which a workspace keeps

---

### What does the cleanup do with an openspec folder that holds a change or a spec?

> It refuses: exit 1, nothing written, the change or the spec named; setup then asks the owner to keep the folder as the store (--keep-openspec) or to move the work first

**Why:** The removal is marked critical by lost data; the one real case holds no change and no spec, so the refusal costs it nothing.

**Not chosen:**

- It removes the folder with the rest of the list: A plan or a spec that git may not hold is lost

---

### What does the step to version 4 change in a file?

> The number of the version only, in a repo file and in a workspace file; the cleanup runs only with --kind workspace

**Why:** Version 4 adds an optional key, so no file of version 3 needs a value; the kind of a folder is settled by setup, section 6 of the settled design.

**Not chosen:**

- It also converts each file below a workspace: The program would guess the kind of a folder, which setup settles with the owner

---

### Where do the rules of the routing from a workspace stand?

> In one file of the grilling skill, WORKSPACE.md, beside RUN.md and AUTONOMY.md; the idea, build and verify skills point at it in their checks of the start

**Why:** The grilling skill holds the files that the three step commands share: RUN.md and AUTONOMY.md.

**Not chosen:**

- The same text in each of the three step commands: Three copies of one rule drift apart

---

### How do the three step commands know that they started in a workspace?

> The folder they start in holds an i2c.yaml with the block workspace; then the checks of the start run on the repo of the work, after the routing has named it, and never on the workspace folder

**Why:** The workspace file states its kind by its block, the owner's answer of 2026-12-09.

**Not chosen:**

- They ask the owner each time: A question in each run, for a fact that the file states

---

### Where does the text of the two sections of a workspace guide come from?

> A file of the plugin, examples/workspace-guide.md, that setup fills and writes into the AGENTS.md of the workspace: the section Workspace with its table of repos and its routing, and a section that says the workspace stores no term and no decision and where each goes

**Why:** Setup copies each file it writes from examples/, as it does with examples/i2c.yaml and examples/verify.md.

**Not chosen:**

- Setup writes the text from its own skill file: The text of a file that setup writes would stand inside a skill, where no test of the examples reads it

---

### Which libraries does the change add?

> None: the scripts use the standard library of Python and PyYAML, which the kit has

**Why:** skills/setup/migrate_config.py imports only the standard library and yaml.

**Not chosen:**

- A library for the file tree: The standard library holds what the cleanup needs

---

### Which config version does this change take, now that the merge of the wider research rule made version 3 current?

> Version 4, as the owner set: the wider research rule took 3, and this change adds a key

**Why:** The owner's order of 2026-12-11 (msg_01M9K6QAHPXEDSAA2P3N5R8EHN) and AGENTS.md:7; the claim that the current version is 2 changed to 3, as that order expected.

**Not chosen:**

- Version 3, folded into the released step: Version 3 is merged and goes out in the next release, and the rule of the repo asks for a new version for a new key

---

### How does the check script hold the key workspace.openspec_store and version 4?

> The block workspace accepts one key, openspec_store, as text; any other key fails and is named; the current version is 4, and a file of version 3 is behind and still works

**Why:** The owner's answers that a workspace stores no term and no decision and names only its OpenSpec store; the rule of the repo on the version, AGENTS.md:7.

**Not chosen:**

- The block workspace accepts any key: A wrong key such as glossary would pass silently, against the owner's answer that a workspace stores no term

---

### What does the domain-modeling skill do with a decision that binds several repos, below a workspace that names a store?

> With no rule of the repo's own, it names the decision to the owner as an open next step to record in the OpenSpec store of the workspace, by its id; it writes nothing into the store and nothing into the workspace

**Why:** The owner's answers that the places of the workspace are the default, that a repo's own rule wins, and that the flow commits nothing in a workspace repo; section 10 of the settled design: how an entry is written in the store stays with the store part.

**Not chosen:**

- It writes the decision into the store itself: A write into another repo, which the owner's answers keep out of a run, and the form of an entry in the store belongs to the store part

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| When is the removal of the workspace guide sections by --kind repo built, and how does the program recognise them? | Move the repo-kind removal to S3: S2 keeps --kind workspace, --keep-openspec and the file conversion of --kind repo; the removal of the two sections and its scenario move to S3 after task 3.2, matched by the two headings and the fixed lines of the template | owner |
| What do the two claims that changed their mark at the refine mean for the decisions that rest on them? | Nothing: the change itself made both facts false, as its decisions intend, so no decision changes | agent |
| How is the change cut into slices? | Five slices: S1 tracer, a workspace file names its store at version 4 (closed); S2 the two kinds of the migration program, --kind workspace with its cleanup, --keep-openspec and the file conversion of --kind repo (on S1); S3 setup in a workspace, which writes the example guide and then gives --kind repo its removal of the two guide sections, matched by the two headings and the fixed lines of the template (on S2); S4 the routing from a workspace and the run of a workspace (on S1); S5 the store of the workspace in the domain-modeling skill (on S1); the reference documents go to the docs pass | agent |

### When is the removal of the workspace guide sections by --kind repo built, and how does the program recognise them?

> Move the repo-kind removal to S3: S2 keeps --kind workspace, --keep-openspec and the file conversion of --kind repo; the removal of the two sections and its scenario move to S3 after task 3.2, matched by the two headings and the fixed lines of the template

**Why:** recommendation: The removal reads the text of the template, so it belongs after the slice that writes the template; only b leaves no file built ahead of its tests and changes no requirement. The match rule is the test writer's judgement, not researched.

**Not chosen:**

- Move the example guide into S2: task 3.2 moves ahead of 2.2, and the program matches the two headings and the fixed lines of the template, skipping the rows of the table of repos: The guide text is written in S2 but tested only by the text tests of S3, so it stands before its tests; S2 grows
- Recognise the sections by heading only: the spec names the second heading now, and the program removes each of the two headings up to the next heading of the same level: A requirement changes, and a Workspace section that the owner wrote by hand is removed, against as setup wrote them

---

### What do the two claims that changed their mark at the refine mean for the decisions that rest on them?

> Nothing: the change itself made both facts false, as its decisions intend, so no decision changes

**Why:** The new marks are the outcome of the closed slice S1: the key workspace.openspec_store and version 4. The decisions were made knowing these facts would change.

**Not chosen:**

- Reopen the decisions that rest on them: It would ask again what S1 built on purpose, from the plan that the owner approved

---

### How is the change cut into slices?

> Five slices: S1 tracer, a workspace file names its store at version 4 (closed); S2 the two kinds of the migration program, --kind workspace with its cleanup, --keep-openspec and the file conversion of --kind repo (on S1); S3 setup in a workspace, which writes the example guide and then gives --kind repo its removal of the two guide sections, matched by the two headings and the fixed lines of the template (on S2); S4 the routing from a workspace and the run of a workspace (on S1); S5 the store of the workspace in the domain-modeling skill (on S1); the reference documents go to the docs pass

**Why:** The owner's answer to the design flaw at S2: the removal of the two guide sections by --kind repo moves to S3, after the example guide, matched by the two headings and the fixed lines of the template.

**Not chosen:**

- Five slices as before, with the removal of the guide sections in S2: The removal reads the text of the template that S3 writes, so S2 cannot test or build it
