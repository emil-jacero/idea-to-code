# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### What does the block say when the run has no thread, because Plannotator is off?

> The block names the run

**Doubt:** With Plannotator off, a box that names the run tells the owner little more than the branch name does.

### How does the worker start script check a name?

> It runs ledger.py name for the form

**Doubt:** A plugin layout where the ledger skill does not sit beside the chief of staff skill would leave start_worker.py unable to find ledger.py.

### How does a title become its kebab form?

> Fold to ASCII, lower-case, each run of other characters to one dash, no dash at either end

**Doubt:** A title written only in a non-Latin script folds to an empty kebab form and cannot be used.

### Which names count as taken for a new run?

> A local or remote branch, an active change folder and a run folder of the project, of the same kebab form

**Doubt:** ledger.py cannot see the names of open Inbox threads, so a suggested name can still be refused when its thread is created.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| Where should a pull request of a run show which run and thread it belongs to? | Both: a line in the PR body and the thread's list | owner |
| Which name does the thread of a run carry? | Your name stands, and the run records it | owner |
| Do the commits of a run name the run too? | No change to commits | owner |
| Where does the session ask for the name when the owner gave none? | In the chat, before the thread exists | agent |
| Does the thread name keep the project prefix? | The thread name is the short title alone | agent |
| What form does the name of a run take? | A short title, and the run name is its kebab form | owner |
| How long may a name be? | At most 3 words and 24 characters | owner |
| Does the change take the run name? | The change takes the run name, unless the run is cut into several changes | owner |
| What does Slice mean in the block at the top of the PR? | The place of the PR in a run cut into several changes | owner |
| What form does the block at the top of the PR take? | A GitHub note box | owner |
| Does the PR of this change carry a breaking mark? | Not breaking | owner |

### Where should a pull request of a run show which run and thread it belongs to?

> Both: a line in the PR body and the thread's list

**Why:** It should be Thread and Slice (optional) and it must stand out and be at the top

**Not chosen:**

- A line in the PR body: The thread name becomes text in a public repo, and the thread side still says nothing
- The thread lists its PRs: On GitHub the PR still says nothing, so you must start from the Inbox
- The run name in the PR title: The title becomes the squash title, so release-please writes the run name into the changelog, and the title no longer has the form of the commit rules

---

### Which name does the thread of a run carry?

> Your name stands, and the run records it

**Why:** Lets do another pass on setting a new naming standard as well please. When i invoke idea-to-code:idea from a terminal in the future i don't want to HAVE to come up with a name but it is optional. The agent should always create a thread in plannotator when i invoke idea and it is a new idea. If i don't give a name then the first question from the agent before it creates the thread is a three suggestions where i have to choose. These suggestions are based on the idea, and follow a scheme that makes it short. Long names are not allowed. A name must be able to be read as a short title.

**Not chosen:**

- Always idea-to-code/<run>: Sessions rename the threads you name, and a thread of six runs carries the name of only one

---

### Do the commits of a run name the run too?

> No change to commits

**Why:** recommendation: You review and merge from the PR, and the squash title on the default branch carries the PR number; a trailer adds lines to history that no step reads.

**Not chosen:**

- A Run trailer on each commit: The squash body repeats the trailer once per commit, and the commit rules of every repo change
- A Run trailer on the plan commit only: Only one commit tells it, and the squash body buries it among the others

---

### Where does the session ask for the name when the owner gave none?

> In the chat, before the thread exists

**Why:** The owner asked for the name question before the thread is created, and with no thread the only place left is the chat where the owner typed the command.

**Not chosen:**

- In a new Inbox thread with a provisional name: The thread would exist before its name is chosen, which the owner ruled out

---

### Does the thread name keep the project prefix?

> The thread name is the short title alone

**Why:** The owner wants a name that reads as a short title, and the Inbox shows each thread under its project already.

**Not chosen:**

- The thread name is <project>/<title>: The Inbox already groups threads by project, and the prefix makes the name longer than a short title

---

### What form does the name of a run take?

> A short title, and the run name is its kebab form

**Why:** recommendation: Your examples (PR Rewrite, Testing optimization) are titles, and a fixed rule turns a title into the folder and branch name with no choice left.

**Not chosen:**

- A kebab name only, for the thread too: A thread named pr-rewrite reads as an identifier, not as a short title

---

### How long may a name be?

> At most 3 words and 24 characters

**Why:** recommendation: It holds every name you picked by hand, and 24 characters keep the branch and run folder short.

**Not chosen:**

- At most 4 words and 32 characters: Names start to read as a sentence
- At most 2 words: Phases review: Verify and Ledger/Capture system would not fit

---

### Does the change take the run name?

> The change takes the run name, unless the run is cut into several changes

**Why:** recommendation: One name from the thread to the branch removes the lookup; the PR block still covers a run cut into several changes.

**Not chosen:**

- The write stage picks the change name, as today: The run folder and branch drift from the thread name, which is the drift that cost you time

---

### What does Slice mean in the block at the top of the PR?

> The place of the PR in a run cut into several changes

**Why:** Yes, i missused the term. I meant when a thread/run has multiple changes

**Not chosen:**

- The build slices that the PR delivers: Every PR holds all slices of its change, so the line always says all of them

---

### What form does the block at the top of the PR take?

> A GitHub note box

**Why:** recommendation: GitHub is where you review and merge, and the note box is the one form that stands out there.

**Not chosen:**

- A bold first line: It stands out less than a box
- A first heading: A heading for one line of facts makes the body look like it has two titles

---

### Does the PR of this change carry a breaking mark?

> Not breaking

**Why:** recommendation: The script and its only caller change together, and old threads keep their names.

**Not chosen:**

- Breaking: A breaking release for a change that every caller in the kit follows at once

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| The run records its thread and its part | lost-data | The command rewrites run.yaml, the state of the run, so a fault in its write could corrupt or drop the events of the run. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Does the naming standard reach the worker sessions that the chief of staff starts? | Yes: a worker and its thread take a short title too | owner |
| Where does a run record its thread and its part, so that a later session can write the PR block? | In run.yaml, written by ledger.py | agent |
| Where does the check of a proposed name live? | A command of ledger.py | agent |
| What does the block say when the run has no thread, because Plannotator is off? | The block names the run | agent |
| Test seam of the name check: where do its tests go? | The command ledger.py name, run as a process on a temp repo | agent |
| Test seam of the run record: where do its tests go? | The commands ledger.py thread and ledger.py part, and the run.yaml they write | agent |
| Test seam of the PR box: where do its tests go? | The command ledger.py block and the text it prints | agent |
| Test seam of the worker name: where do its tests go? | start_worker.py with --print, as maintainer/test_start_worker.py runs it | agent |
| Test seam of the skill texts | Not proven by a test: verify reads the texts | agent |
| Test seam of the skill texts: where do the tests of the new rules in the skill texts go? | No word test: verify reads the texts, and the build starts now | owner |

### Does the naming standard reach the worker sessions that the chief of staff starts?

> Yes: a worker and its thread take a short title too

**Why:** recommendation: The PR block names the thread, and a second form for workers brings back the mismatch you want gone.

**Not chosen:**

- No: workers keep the project/run form: Threads of workers and threads of terminal runs follow two standards in one Inbox

---

### Where does a run record its thread and its part, so that a later session can write the PR block?

> In run.yaml, written by ledger.py

**Why:** run.yaml is the state of the run that every step command reads, ledger.py is its one writer, and the planned context system already plans a thread event that a later conversion can fill from this key.

**Not chosen:**

- In the context log of the planned context system: That system is six parked changes that merge after Ship; the PR block cannot wait for them
- In each change folder: The thread exists before any change folder, and the Idea phase and its questions need it first

---

### Where does the check of a proposed name live?

> A command of ledger.py

**Why:** The check is a count, a kebab form and a lookup of taken names, which code does exactly; ledger.py already owns the run name.

**Not chosen:**

- A rule in the text of the Idea skill only: A model counts words and characters by eye and misses the taken names
- A new script beside the Idea skill: A second tool beside ledger.py, which already writes the run name with rename

---

### What does the block say when the run has no thread, because Plannotator is off?

> The block names the run

**Why:** The block exists to tie a PR to where its talk happened; with no thread the run folder holds that talk, and its name is the run name.

**Not chosen:**

- No block: A PR with Plannotator off would again tell nothing of where it comes from

---

### Test seam of the name check: where do its tests go?

> The command ledger.py name, run as a process on a temp repo

**Why:** The command is what the Idea phase and the start script call; a temp git repo with branches and change folders stands in for the real one.

---

### Test seam of the run record: where do its tests go?

> The commands ledger.py thread and ledger.py part, and the run.yaml they write

**Why:** The tests in maintainer/test_ledger.py already run ledger.py as a process on a run folder and read run.yaml; the record is proven the same way.

---

### Test seam of the PR box: where do its tests go?

> The command ledger.py block and the text it prints

**Why:** The box is text that one command prints; the render on GitHub is settled once by the evidence of the note box.

**Not chosen:**

- A real PR on GitHub: A test that edits a public PR is slow, needs the network and leaves traces

---

### Test seam of the worker name: where do its tests go?

> start_worker.py with --print, as maintainer/test_start_worker.py runs it

**Why:** With --print the script checks the name and prints the start line without starting claude, which is how its tests run today.

---

### Test seam of the skill texts

> Not proven by a test: verify reads the texts

**Why:** The owner chose no word tests for the skill texts; verify's read and the tree check cover them.

**Kept:** The skill texts still get no word test; only the start of the build moved.

---

### Test seam of the skill texts: where do the tests of the new rules in the skill texts go?

> No word test: verify reads the texts, and the build starts now

**Why:** If we finish faster here any other PRs will just have to analyse and fix the conflicts

**Not chosen:**

- No word test: verify reads the texts, and the text slices build after #64 merges: The change waits for #64
- Word tests now, under today's rule: #64 deletes these tests again

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Where is the form of the PR box fixed? | A command ledger.py block that prints it | agent |
| How does the worker start script check a name? | It runs ledger.py name for the form | agent |
| Which spec holds the rule of the PR box? | A new capability, pull-request | agent |
| How does a title become its kebab form? | Fold to ASCII, lower-case, each run of other characters to one dash, no dash at either end | agent |
| What counts as a word and as a character of the limit? | Words split on white space; characters of the title after trimming | agent |
| Which names count as taken for a new run? | A local or remote branch, an active change folder and a run folder of the project, of the same kebab form | agent |
| What form do the thread and part records take in run.yaml? | thread with name and id, and part with number, of and after, both before events | agent |
| Does the change add or bump a library? | No library | agent |

### Where is the form of the PR box fixed?

> A command ledger.py block that prints it

**Why:** One command prints the same box for the draft and for Ship, and its tests fix the form.

**Not chosen:**

- A template in the text of the pr skill: A model rebuilds the box from words each time, and the form drifts between PRs

---

### How does the worker start script check a name?

> It runs ledger.py name for the form

**Why:** The limits have one home in ledger.py; the start script asks it for the form only, since a worker may resume a run whose name is taken by design.

**Not chosen:**

- It keeps its own copy of the limits: The limits stand in two files and can drift apart

---

### Which spec holds the rule of the PR box?

> A new capability, pull-request

**Why:** The pr skill has no spec today, and the box spans the draft and Ship.

**Not chosen:**

- The idea-phase spec, beside the draft title: The box is written at the draft and again at Ship, so the Idea phase is the wrong home

---

### How does a title become its kebab form?

> Fold to ASCII, lower-case, each run of other characters to one dash, no dash at either end

**Why:** It gives pr-rewrite, ledger-capture-system and phases-review-verify from the owner's names, and every result is a valid branch and folder name.

---

### What counts as a word and as a character of the limit?

> Words split on white space; characters of the title after trimming

**Why:** Ledger/Capture system then counts as two words and 21 characters, which matches how the owner reads it.

---

### Which names count as taken for a new run?

> A local or remote branch, an active change folder and a run folder of the project, of the same kebab form

**Why:** These are the places that the name check of the Idea phase compares today; an archived change has a date prefix and does not clash.

---

### What form do the thread and part records take in run.yaml?

> thread with name and id, and part with number, of and after, both before events

**Why:** It follows the autonomy block, which ledger.py already writes before events, and every reader of run.yaml takes unknown keys.

---

### Does the change add or bump a library?

> No library

**Why:** The code is Python with PyYAML, which ledger.py already uses.

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Four slices: the name and the thread record in the Idea phase; the PR box and the thread's PR list; the change name and the part record; the worker name | agent |

### How is the change cut into slices?

> Four slices: the name and the thread record in the Idea phase; the PR box and the thread's PR list; the change name and the part record; the worker name

**Why:** Each slice pairs a command with the skill text that calls it, so each delivers scenarios end to end; slice 1 crosses the command, run.yaml and the Idea skill, so it is the tracer bullet.

**Kept:** Each slice pairs a command with its text and has command tests, so the cut holds when the build starts now.

**Not chosen:**

- Two slices: all commands first, then all skill texts: A slice of commands alone delivers no scenario that a user sees, and the texts slice would be large
