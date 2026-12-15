# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### What does the sorted list print?

> The open entries in groups: security first, then one group per file, the file with the most entries first (ties: the oldest entry, then the path); a group line with its name and count, then one line per entry, oldest first, with id, type, place and the text cut at 100 characters; picked entries left out

**Doubt:** A cut at 100 characters can drop the very words that tell two entries of one file apart, since every text opens with the name of a smell.

### How does picked map the state of a branch to a proposal?

> Any merged pull request of the branch: fixed; else an open one: keep; else a closed one: release; else, with no local branch and no remote-tracking branch of that name: release; else keep

**Doubt:** A branch that lives only on the remote and was not fetched reads as gone, so tidy could propose to release an entry whose work goes on.

### What does the road of a fix outside a change hold?

> The owner's yes to the road also covers a push and a draft pull request; the session names the branch with the name check, picks the entries with it, makes the fix from the fresh default branch (test first for code, as the tdd skill says; a plain edit for a doc), commits with the commit skill, and opens the draft with the pr skill

**Doubt:** The owner may want to see the diff of a small fix before it is pushed, which this yes skips.

## Changed in the build

### Who reads the entries at tidy?

- **Before:** One reader sub-agent of the size large, with the brief TIDY.md: it reads every open entry and its place on main, and returns the proposals of duplicates and of gone or fixed problems, with a reason each
- **Now:** Readers of the size large with the brief TIDY.md, each reading its open entries and their places on the fetched remote ref of the default branch: one reader up to 40 open entries, and past 40 more than one, each with whole file groups, their proposals merged into the one question of tidy
- **Decided by:** agent

### Where do the picked state and the issue link stand in an entry?

- **Before:** pick sets state picked and adds picked with at and branch; release sets state open and removes picked; issue adds issue with the link; an entry without these keys has none, so old entries need no change
- **Now:** pick sets state picked and adds picked with at, branch, thread_id and thread_name (the thread of the run that picks it, null when the call gives none); release sets state open and removes picked; issue adds issue with the link; an entry without these keys has none, so old entries need no change
- **Decided by:** owner

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| When you pick up an entry of the debt log, what does the skill start? | The skill proposes one of the two by the size of the work, and you confirm before it starts | owner |
| Does the log mark an entry that is being worked on? | Yes: a new state, picked, that names the branch of the work; the entry stays in the log until it is closed | owner |
| Does the skill open a GitHub issue from an entry when you ask for one? | Yes, on your word only: it opens the issue from the entry and writes the link of the issue into the entry, which stays in the log | owner |
| Does tidy close entries by itself, or propose each close for your yes? | It proposes: it lists each close with its reason, and you confirm them in one answer, one box per close | owner |
| What counts as a duplicate for tidy? | The same problem: a reader judges from the words and the place, so other lines or words still count; the oldest entry stays, and each newer one closes as dropped and names the one that stays | owner |
| When does tidy count the problem of an entry as gone or fixed? | A reader reads the place on main: a file that is gone, or moved into the archive of a change, closes the entry as dropped; a problem that no longer stands there closes it as fixed; any other moved file keeps it | owner |
| In what order does the skill list the open entries for you to pick from? | Security first, then by file: the file with the most entries first, and the oldest entry first inside a file | owner |
| Where does the skill ask you and report, when Plannotator is on? | Asks to create a new thread and proposes a name just like Idea does | owner |
| Does this change also fix the open debt entries of the debt tool itself? | None: the skill's first real pick-up takes them, as a test of the skill | owner |
| What is the skill called? | debt, typed /idea-to-code:debt | agent |
| Which log does the skill work on? | The log of the project of the repo it runs in, as debt.py path prints it | agent |
| Does the sort write anything to the log? | No: it prints a view and writes nothing | agent |
| Where else should the project and the thread of an entry show? | My mistake, it was already included | owner |
| What makes a pick-up small enough for a fix outside a change? | Small when the picked entries sit in at most two files and the fix changes no spec, no command or file format and no reference doc; anything else is a run | owner |

### When you pick up an entry of the debt log, what does the skill start?

> The skill proposes one of the two by the size of the work, and you confirm before it starts

**Why:** recommendation: Most entries are small and local (36 of 56 come from the smell check, and 11 sit in one file), and the full flow suits the few that are wide. My judgement on the survey of the log.

**Not chosen:**

- The idea of a new run: the skill starts the Idea phase with the picked entries as the idea: A three-line fix costs a grill, two gates and verify passes
- A fix outside a change: one agent writes a test and the fix on a new branch, with one pull request: A fix that spans several files or changes a spec gets no plan and no verify
- Nothing: the skill marks the entries as picked and prints a brief, and you start the work yourself: Picking up does no work: you still type the next command

---

### Does the log mark an entry that is being worked on?

> Yes: a new state, picked, that names the branch of the work; the entry stays in the log until it is closed

**Why:** recommendation: You asked that the log keep track of the status, and one state with the branch is the least that shows work in progress. Your words in the Verify thread.

**Not chosen:**

- No: an entry stays open until its fix closes it: Two sessions can pick the same entry, and you cannot see what is in work

---

### Does the skill open a GitHub issue from an entry when you ask for one?

> Yes, on your word only: it opens the issue from the entry and writes the link of the issue into the entry, which stays in the log

**Why:** recommendation: Your words in the Verify thread name issues as a form that some debt takes, with the raw form always in the log.

**Not chosen:**

- No, not in this change: you open an issue by hand when you want one: The log cannot say which entries have an issue

---

### Does tidy close entries by itself, or propose each close for your yes?

> It proposes: it lists each close with its reason, and you confirm them in one answer, one box per close

**Why:** recommendation: No command reopens an entry, and a file that moved looks like a file that is gone: two entries of this log name files that the archive of their change moved. The survey of the log.

**Not chosen:**

- It closes by itself and reports what it closed: A wrong close needs a hand edit of two files to undo
- It closes the sure cases by itself, such as a file that no longer exists, and proposes the rest: A file can move rather than vanish, so even a sure case can be wrong

---

### What counts as a duplicate for tidy?

> The same problem: a reader judges from the words and the place, so other lines or words still count; the oldest entry stays, and each newer one closes as dropped and names the one that stays

**Why:** recommendation: The duplicates of this log differ in lines and words (lines 9 to 11 against line 9 of one file), so only a judgement finds them. The survey of the log.

**Not chosen:**

- The same file and lines that overlap, with no judgement: Misses the same problem at another line, and joins two problems in one function
- Only what the tool refuses now: tidy looks for no duplicates: The duplicates stay in the log

---

### When does tidy count the problem of an entry as gone or fixed?

> A reader reads the place on main: a file that is gone, or moved into the archive of a change, closes the entry as dropped; a problem that no longer stands there closes it as fixed; any other moved file keeps it

**Why:** recommendation: A later change can fix an entry without closing it, and only a read of the file shows that. My judgement, not researched.

**Not chosen:**

- Only when the file no longer exists, with no reader: A fixed problem stays open, and a moved file counts as gone

---

### In what order does the skill list the open entries for you to pick from?

> Security first, then by file: the file with the most entries first, and the oldest entry first inside a file

**Why:** recommendation: The log clusters by file (11, 8 and 4 entries in three files), and a pick of a cluster closes the most debt per piece of work. The survey of the log.

**Not chosen:**

- By type, then the oldest first: Scatters the entries of one file
- By a reader's estimate of the value and the size of each fix, made at each sort and written nowhere: Costs a reader over every entry at each sort, and the estimate can be wrong
- By id, as the debt tool lists them now, with a filter by type or change: Gives no help in picking

---

### Where does the skill ask you and report, when Plannotator is on?

> Asks to create a new thread and proposes a name just like Idea does

**Why:** A thread may contain one large debt or a group of smaller ones. It seems logical the debt starts from Idea like everything else.

**Not chosen:**

- In the chat where you invoke it, as setup does: When you invoke it and walk away, it waits in a chat you are not watching
- In one standing Inbox thread per project, named Debt log, so you can answer from any device: One more thread, which stays open

---

### Does this change also fix the open debt entries of the debt tool itself?

> None: the skill's first real pick-up takes them, as a test of the skill

**Why:** recommendation: It keeps the change on the skill, and the first pick-up then tests the skill on real debt. My judgement, not researched.

**Not chosen:**

- Only the short text: the record tool asks its reader for one line, so the list reads well from now on; the old entries keep their long text: Touches verify's record tool and the briefs of its readers
- All five: A wider change, with more to verify

---

### What is the skill called?

> debt, typed /idea-to-code:debt

**Why:** A short name that matches the debt tool, debt.py.

**Not chosen:**

- debt-log, typed /idea-to-code:debt-log: Longer to type, and debt log is the glossary's name of the file, not of the work on it

---

### Which log does the skill work on?

> The log of the project of the repo it runs in, as debt.py path prints it

**Why:** The debt tool already finds the log from the repo, in every worktree.

**Not chosen:**

- Any project's log, named by an argument: A second way to name a project, for a need that nobody stated

---

### Does the sort write anything to the log?

> No: it prints a view and writes nothing

**Why:** The owner asked for a log that is not complex; a view computed at each sort needs no field.

**Not chosen:**

- Yes: it stores a priority in each entry: A field that goes stale, in a log that you asked to keep simple

---

### Where else should the project and the thread of an entry show?

> My mistake, it was already included

**Why:** Show me an example debt to inspect

**Not chosen:**

- In the picked state: the entry also records the thread of the work that picked it, beside the branch: Two more fields in the picked state
- In the sorted list: each line names the thread the entry came from: A longer line per entry
- In the issue: the issue names the project the entry came from: The repo of the issue already names the project
- Nowhere else: the entry holds them, and that is enough: The thread of the work that picks an entry is not recorded

---

### What makes a pick-up small enough for a fix outside a change?

> Small when the picked entries sit in at most two files and the fix changes no spec, no command or file format and no reference doc; anything else is a run

**Why:** recommendation: The log clusters by file, and verify is what guards a change of a spec or a contract. The survey of the log and the debt-log spec.

**Not chosen:**

- Small only for one entry in one file: A cluster of 11 entries in one file becomes 11 short fixes or one run
- Small when a reader expects the fix under about 50 changed lines: A guess of size before the work, which can be far off

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| Picking an entry marks it picked | lost-data | The pick rewrites debt.yaml, which verify writes too, so a fault in the write can lose entries or the pick. | agent |
| Tidy closes only the entries that the owner confirms | lost-data | A close moves an entry out of the log and no command reopens it, so a close that the owner did not confirm loses debt. | agent |
| An issue from an entry passes its text to no shell | security | The text of an entry holds code spans in backticks and goes to a command, gh issue create, where a shell would run them. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Which parts does the change have? | Four parts: the debt tool (a picked state, a link, a sorted list), the debt skill with the brief of its tidy reader, the hand-over of the skill's thread to an Idea run, and the docs with the tree check's list of skills | agent |
| When a pick-up becomes a run, which thread does the run use? | The skill's thread: the Idea run takes the thread that the skill started for this debt, and names the run after it | agent |
| Where does the sort of the open entries live? | In the debt tool, as an order of its list | agent |
| Test seam of the debt tool: where do the tests of the picked state, the link and the sorted list go? | The command line of the debt tool, run as a process with a temporary home folder and a temporary repo, as the tests of the debt log do now | agent |
| Test seam of the skill text: where do the tests of the skill's own steps go? | Not proven by a test: the skill text and the brief of its reader are text, which the suite does not test by its words; verify's readers read them | rule |
| Who closes a picked entry once its work is merged? | Tidy: it asks the host about the branch of each picked entry, proposes to close it as fixed when its pull request merged, and to put it back to open when the pull request closed unmerged or the branch is gone; you confirm with the other closes | owner |
| Test seam of the host calls: where do the skill's calls to the host live, and where do their tests go? | In the debt tool, as two commands that call gh with no shell; their tests run the tool with a stand-in gh on the path | owner |
| Test seam of the new skill folder: where do the tests that the tree accepts it go? | The tree check over the repo tree, which the check command runs before every commit, with its list of skill folders | agent |
| Gap: which critical behaviours and answers of the owner does no seam catch? | Not proven by a test: that tidy closes only the entries the owner confirmed, the road it proposes by size, the reader's judgement of duplicates and of a gone or fixed problem, and the thread that each run of the skill starts; the session carries them out from the skill text, and the debt tool closes only the id that it is given, which its tests pin | agent |
| Test seam of the thread hand-over: where do the tests of the run that takes the skill's thread go? | Not proven by a test: the hand-over is text in the debt skill and the inbox skill; the Idea run takes the run name from the words that the skill passes, and the Inbox joins the open thread of that name | rule |

### Which parts does the change have?

> Four parts: the debt tool (a picked state, a link, a sorted list), the debt skill with the brief of its tidy reader, the hand-over of the skill's thread to an Idea run, and the docs with the tree check's list of skills

**Why:** The answers add a state, a field and an order to the log, which only the debt tool writes, and a skill that runs them.

**Not chosen:**

- One part: the skill does everything in its text, and the debt tool stays as it is: The picked state and the sort are writes and orders that a text cannot hold safely, and the pick is a critical write

---

### When a pick-up becomes a run, which thread does the run use?

> The skill's thread: the Idea run takes the thread that the skill started for this debt, and names the run after it

**Why:** The owner's why for the thread: a thread holds one large debt or a group of small ones, and the debt starts from Idea like everything else.

**Not chosen:**

- A thread of its own, which Idea starts as for any run: Two threads for one piece of debt work, while the owner's why on the thread says that the debt starts from Idea in one thread

---

### Where does the sort of the open entries live?

> In the debt tool, as an order of its list

**Why:** The order is a fixed rule on fields that the tool reads, so the tool can apply it and a test can prove it.

**Not chosen:**

- In the skill text, as a rule that the session applies by hand: A session that sorts 56 entries by hand can slip, and no test can prove it

---

### Test seam of the debt tool: where do the tests of the picked state, the link and the sorted list go?

> The command line of the debt tool, run as a process with a temporary home folder and a temporary repo, as the tests of the debt log do now

**Why:** The repo tests the debt tool at its command line (maintainer/test_debt_log.py:255), and the skill reads only its output.

**Not chosen:**

- The functions inside the debt tool, called from the tests: Misses the exit codes and the output that the skill reads, which the repo pins at the command line

---

### Test seam of the skill text: where do the tests of the skill's own steps go?

> Not proven by a test: the skill text and the brief of its reader are text, which the suite does not test by its words; verify's readers read them

**Why:** The suite holds no word test, and a slice of text only is built with no test steps.

**Not chosen:**

- Tests of the words of the skill: The suite holds no word test (plugin-release spec, The suite holds no word test)

---

### Who closes a picked entry once its work is merged?

> Tidy: it asks the host about the branch of each picked entry, proposes to close it as fixed when its pull request merged, and to put it back to open when the pull request closed unmerged or the branch is gone; you confirm with the other closes

**Why:** recommendation: Only the host sees your merge, and you chose that tidy proposes every close. Your tidy answer and the host lookup in the survey.

**Not chosen:**

- The work itself: the run's last step, or the fix outside a change, closes the entry as fixed when it marks its pull request ready: An entry closes before the merge, and stays closed if you never merge
- You: you close it by asking the skill, with no lookup: You must remember each close

---

### Test seam of the host calls: where do the skill's calls to the host live, and where do their tests go?

> In the debt tool, as two commands that call gh with no shell; their tests run the tool with a stand-in gh on the path

**Why:** recommendation: Opening an issue is marked critical for security, and only a seam in the tool can prove that no shell reads the text. My judgement, not researched.

**Not chosen:**

- In the skill text: the session writes the issue body to a file, runs gh itself, then writes the link with the debt tool: Misses: a quoting slip that runs code from an entry, and a wrong reading of the host's answer

---

### Test seam of the new skill folder: where do the tests that the tree accepts it go?

> The tree check over the repo tree, which the check command runs before every commit, with its list of skill folders

**Why:** maintainer/check_tree.py fails when skills/ does not hold exactly the listed folders.

**Not chosen:**

- A new test of the folder: The tree check already fails on a skill folder that its list does not name

---

### Gap: which critical behaviours and answers of the owner does no seam catch?

> Not proven by a test: that tidy closes only the entries the owner confirmed, the road it proposes by size, the reader's judgement of duplicates and of a gone or fixed problem, and the thread that each run of the skill starts; the session carries them out from the skill text, and the debt tool closes only the id that it is given, which its tests pin

**Why:** These are steps that the session takes from the skill text, and the suite holds no word test; the parts that a tool carries (one id per close, the pick, the sort, the host calls) have a seam.

---

### Test seam of the thread hand-over: where do the tests of the run that takes the skill's thread go?

> Not proven by a test: the hand-over is text in the debt skill and the inbox skill; the Idea run takes the run name from the words that the skill passes, and the Inbox joins the open thread of that name

**Why:** The hand-over is text that the session follows, the idea skill needs no change, and the suite holds no word test.

**Not chosen:**

- Tests of the words of the debt and inbox skills: The suite holds no word test (plugin-release spec, The suite holds no word test)

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Which commands does the debt tool gain, and what do they do? | pick <id>... --branch <name> (open to picked, all or none), release <id>... (picked to open), list --sorted (the open entries in the pick order), issue <id> (opens the issue and writes its link), picked (each picked entry with the state of its pull request and the proposal) | agent |
| Does the refusal of the same debt twice cover a picked entry? | Yes: add refuses the place and the text of an entry that is open or picked | agent |
| What does the sorted list print? | The open entries in groups: security first, then one group per file, the file with the most entries first (ties: the oldest entry, then the path); a group line with its name and count, then one line per entry, oldest first, with id, type, place and the text cut at 100 characters; picked entries left out | agent |
| What does an issue opened from an entry hold? | Title: the id and the text cut at 70 characters; body: the type, the place with the short found commit, the text, the why when it differs, the project and the change, pass and check that found it; never the thread | rule |
| How do the two host commands call gh? | As a list of arguments with no shell, from the repo root: issue writes the body to a temporary file outside the repo and passes --body-file, and reads the link from the last line of the output; picked runs gh pr list --head <branch> --state all --json number,state,url; gh missing or failing exits 1 and writes nothing | agent |
| How does picked map the state of a branch to a proposal? | Any merged pull request of the branch: fixed; else an open one: keep; else a closed one: release; else, with no local branch and no remote-tracking branch of that name: release; else keep | agent |
| Where do the files of the change stand? | The skill in skills/debt/ with SKILL.md and TIDY.md, the brief of the tidy reader; debt.py stays in skills/slice-build/, where verify's record tool imports it | agent |
| What does the road of a fix outside a change hold? | The owner's yes to the road also covers a push and a draft pull request; the session names the branch with the name check, picks the entries with it, makes the fix from the fresh default branch (test first for code, as the tdd skill says; a plain edit for a doc), commits with the commit skill, and opens the draft with the pr skill | agent |
| Does the change add a library? | No: the debt tool uses Python, PyYAML and the version control tool as now, and gh, which the flow already calls | agent |
| Which glossary entries go into the plan? | All three: the new entries Picked entry and Tidy, and the changed entry Debt log, each as written in the question | owner |
| Who reads the entries at tidy? | Readers of the size large with the brief TIDY.md, each reading its open entries and their places on the fetched remote ref of the default branch: one reader up to 40 open entries, and past 40 more than one, each with whole file groups, their proposals merged into the one question of tidy | agent |
| Where do the picked state and the issue link stand in an entry? | pick sets state picked and adds picked with at, branch, thread_id and thread_name (the thread of the run that picks it, null when the call gives none); release sets state open and removes picked; issue adds issue with the link; an entry without these keys has none, so old entries need no change | owner |

### Which commands does the debt tool gain, and what do they do?

> pick <id>... --branch <name> (open to picked, all or none), release <id>... (picked to open), list --sorted (the open entries in the pick order), issue <id> (opens the issue and writes its link), picked (each picked entry with the state of its pull request and the proposal)

**Why:** Each command does one thing that the skill calls at one step, and the host calls stay out of list, which works offline.

**Not chosen:**

- One command, debt.py tidy, that does the lookups and prints every proposal: Mixes the reads of the host with the writes of the log in one command, and hides the pick and the release that the skill needs alone

---

### Does the refusal of the same debt twice cover a picked entry?

> Yes: add refuses the place and the text of an entry that is open or picked

**Why:** A picked entry is still debt in the log, so the same place and text is the same debt.

**Not chosen:**

- No: only an open entry, as now: A pass of verify could add the debt that a branch is fixing as a new open entry

---

### What does the sorted list print?

> The open entries in groups: security first, then one group per file, the file with the most entries first (ties: the oldest entry, then the path); a group line with its name and count, then one line per entry, oldest first, with id, type, place and the text cut at 100 characters; picked entries left out

**Why:** The owner picks a cluster by file, and the text of an entry is as long as its why.

**Not chosen:**

- One flat line per entry in that order, with the whole text: Lines of about 400 characters, because the text of every entry repeats its why, and no line shows where a cluster starts

---

### What does an issue opened from an entry hold?

> Title: the id and the text cut at 70 characters; body: the type, the place with the short found commit, the text, the why when it differs, the project and the change, pass and check that found it; never the thread

**Why:** The debt-log spec says the thread of an entry stands only in the debt log.

**Not chosen:**

- The whole entry as YAML, the thread included: The debt-log spec keeps the thread of an entry in the debt log only, and an issue is public

---

### How do the two host commands call gh?

> As a list of arguments with no shell, from the repo root: issue writes the body to a temporary file outside the repo and passes --body-file, and reads the link from the last line of the output; picked runs gh pr list --head <branch> --state all --json number,state,url; gh missing or failing exits 1 and writes nothing

**Why:** The critical mark on the issue: no shell may read the text of an entry.

**Not chosen:**

- Through a shell line built from the entry: The shell runs the code in backticks that an entry's text holds

---

### How does picked map the state of a branch to a proposal?

> Any merged pull request of the branch: fixed; else an open one: keep; else a closed one: release; else, with no local branch and no remote-tracking branch of that name: release; else keep

**Why:** The owner's answer: close as fixed on a merge, back to open when the pull request closed unmerged or the branch is gone.

**Not chosen:**

- Merged: fixed; anything else: keep: A picked entry whose work stopped stays picked for ever, which the owner's answer on tidy rules out

---

### Where do the files of the change stand?

> The skill in skills/debt/ with SKILL.md and TIDY.md, the brief of the tidy reader; debt.py stays in skills/slice-build/, where verify's record tool imports it

**Why:** The record tool imports debt.py from beside it.

**Not chosen:**

- Move debt.py into skills/debt/: Breaks the import of the record tool and every link to debt.py in the docs, for no change of behaviour

---

### What does the road of a fix outside a change hold?

> The owner's yes to the road also covers a push and a draft pull request; the session names the branch with the name check, picks the entries with it, makes the fix from the fresh default branch (test first for code, as the tdd skill says; a plain edit for a doc), commits with the commit skill, and opens the draft with the pr skill

**Why:** The road proposal names the push and the draft, so the owner's yes is the ask that a push needs.

**Not chosen:**

- The session asks again before the push: A second question for a small fix, after the owner has already said yes to its road

---

### Does the change add a library?

> No: the debt tool uses Python, PyYAML and the version control tool as now, and gh, which the flow already calls

**Why:** gh is a tool that the pr skill and the tracking skill already call.

---

### Which glossary entries go into the plan?

> All three: the new entries Picked entry and Tidy, and the changed entry Debt log, each as written in the question

**Why:** The owner ticked all three entries, which was the recommendation: the change adds two words and makes the old Debt log entry false.

**Not chosen:**

- New: Picked entry: One more entry
- New: Tidy: One more entry
- Changed: Debt log, which now holds open and picked entries and names the debt skill: None
- None of them: The glossary says the log holds open entries only, which the change makes false

---

### Who reads the entries at tidy?

> Readers of the size large with the brief TIDY.md, each reading its open entries and their places on the fetched remote ref of the default branch: one reader up to 40 open entries, and past 40 more than one, each with whole file groups, their proposals merged into the one question of tidy

**Why:** The Risks section of the design asks that a log too long for one reader is read in groups by more than one, and whole file groups keep the duplicates of one file with one reader.

**Not chosen:**

- One reader of the size large for every open entry, however long the log: A log of a few hundred entries may not fit in the context of one reader
- The session itself: A long log fills the session's context, and the session has the owner's talk to keep

---

### Where do the picked state and the issue link stand in an entry?

> pick sets state picked and adds picked with at, branch, thread_id and thread_name (the thread of the run that picks it, null when the call gives none); release sets state open and removes picked; issue adds issue with the link; an entry without these keys has none, so old entries need no change

**Why:** When state = picked. Should we make the agent write down what thread that is working on it? I think that it is. So one thread name and id for the registration of the debt then another for when it is picked up.

**Not chosen:**

- pick sets state picked and adds picked with at and branch; release sets state open and removes picked; issue adds issue with the link; an entry without these keys has none: The log names the branch of a pick but not the thread that works on it
- Every entry gains the keys picked and issue, empty until set, and a migration fills the old entries: A rewrite of 56 old entries for keys that most of them never use

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Six slices: S1 the tracer bullet, pick and release in the debt tool with the skill folder, its pick-up step and the tree check's list; S2 the sorted list; S3 the issue command with a stand-in gh; S4 the picked command with a stand-in gh; S5 the rest of the skill text, tidy with its reader brief, the sort, the issue and the road by size (text only); S6 the thread of the debt skill in the inbox skill (text only) | agent |

### How is the change cut into slices?

> Six slices: S1 the tracer bullet, pick and release in the debt tool with the skill folder, its pick-up step and the tree check's list; S2 the sorted list; S3 the issue command with a stand-in gh; S4 the picked command with a stand-in gh; S5 the rest of the skill text, tidy with its reader brief, the sort, the issue and the road by size (text only); S6 the thread of the debt skill in the inbox skill (text only)

**Why:** S1 crosses the skill, the tool and the log; each later slice adds one command or one block of text; the idea skill needs no change.

**Not chosen:**

- Two slices: all of the debt tool, then all of the text: The first slice would cross no layer of the skill, and one slice of five commands is too wide for one tests commit
