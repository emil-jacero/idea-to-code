# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### Where does the hand-back of a writer that needs a library go?

> To the owner, as a question in the build with the sheet of the library check; a yes goes into the Libraries section of the plan before a fresh writer goes on

**Doubt:** If writers often need a small library, each hand-back stops the build for an owner answer, which slows a run at the autonomy run.

### What form does the key for a list of tests take?

> A map: command, a list of the words of the command, run with no shell; each, path or folder, for how one test file becomes an argument (path when absent)

**Doubt:** A test runner that takes its tests as one filter, such as go test -run or a single pattern, has no form in a list of words with each set to path or folder, so such a repo runs the whole suite at each slice.

### What form does the record of a build take in the run folder?

> build-record.md with the headings of the build report; the session adds each item as it happens, and the report is written from it and from the numbers of the runner

**Doubt:** The run folder lives outside the repo, so a build stopped on one machine and resumed on another loses its record, and the report of the resume lacks those items.

### How does the code writer restore the code after it breaks it for the break check?

> It copies the file outside the repo before the break, runs the test, puts the copy back and compares the two, because its code is not committed yet

**Doubt:** A break that touches more than one file, or a copy put back from the wrong place, leaves the uncommitted code changed, and the compare catches it only for the file that was copied.

### What form does a worked example take?

> The four headings of the template in the same order, the kinds of test as a table with the six columns, about 40 lines, plain lines with no quote and no link; the research notes stay with the change as its evidence

**Doubt:** The research notes rest partly on model summaries of pages and leave several costs not settled, so an example can state a catch or a cost that the docs of its tool do not support.

## Changed in the build

### Does each topic of Program design have a switch in the config file?

- **Before:** Yes: each topic is on or off in i2c.yaml, and the agent decides a topic that is off by itself
- **Now:** Yes: each topic is on or off in i2c.yaml, and the agent decides a topic that is off by itself, except a point of the owner's five kinds (a new dependency, a public contract, a breaking change, a security trade-off, scope), which still goes to the owner
- **Decided by:** owner

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| Is the Build change one change, or two? | Two changes: the tests and the run of a build first, then the docs system | owner |
| May the test strategy document of a repo add the project's own criteria of a critical behaviour? | Yes: the document may list criteria of the project beside the four | owner |
| Which change adds the keys for coverage and for planted bugs, which only verify reads? | The Verify change, which reads them | owner |
| Who writes the kit's own copies of the new files that setup writes? | A run of setup after the release, in a pull request of its own | owner |
| How should the Build phase be staged? | Trouble as a branch, and a stage for the end | owner |
| May the code writer depart from a decision in `decisions.md`? | The owner's answers bind, the agent's choices are defaults | owner |
| What happens when the whole suite fails after the last slice? | The build finds the slice and fixes it | owner |
| Where must the whole test suite run, once each slice has a test scope? | End of build and verify | owner |
| Who defines what runs for a slice? | A list, and the config runs it | owner |
| Which commands run through the timing tool? | Every command of `i2c.yaml` | owner |
| Does each test state what it proves and what makes it fail? | The scenario and `Fails when` | owner |
| Which tests get a break check after the code is written? | The tests of critical behaviours | owner |
| What does the flow record against over-testing? | Numbers, and two findings at verify | owner |
| How does the flow test a rule? | By its edges, and by a property test where the repo names a tool for it | owner |
| What may the build do about a library? | Add none | owner |
| What form does the lasting part of the test strategy take in a repo? | Both: the commands as keys in i2c.yaml, the rest as a document that i2c.yaml points to, and setup writes the first version | owner |
| When a topic of Program design is switched off, does a new library or a new public interface still come to you? | Your decisions still come to you: an off topic is decided by the agent alone, except a point of your five kinds (a new dependency, a public contract, a breaking change, a security trade-off, scope); a date library the repo lacks still comes to you with its sheet | owner |
| Does each topic of Program design have a switch in the config file? | Yes: each topic is on or off in i2c.yaml, and the agent decides a topic that is off by itself, except a point of the owner's five kinds (a new dependency, a public contract, a breaking change, a security trade-off, scope), which still goes to the owner | owner |

### Is the Build change one change, or two?

> Two changes: the tests and the run of a build first, then the docs system

**Why:** recommendation: The cost of verify grows with the size of a change: Idea change B with 9 slices took five passes. The docs system is a part of its own, with its own setup files and its own readers. Source: the build report of Idea change B, and my count of the parts.

**Not chosen:**

- One change with every part: About 15 slices: the longest build and verify of the flow so far

---

### May the test strategy document of a repo add the project's own criteria of a critical behaviour?

> Yes: the document may list criteria of the project beside the four

**Why:** recommendation: It closes the gap that Idea change B wrote down, and the document that holds the criteria is made in this change anyway. My judgement, not researched.

**Not chosen:**

- No: the four stay the only criteria: The gap that Idea change B wrote down stays open

---

### Which change adds the keys for coverage and for planted bugs, which only verify reads?

> The Verify change, which reads them

**Why:** recommendation: A key with no reader cannot be tested against its use, and the Verify change raises the version for its own keys anyway. My judgement, not researched.

**Not chosen:**

- This change, with the other test keys: Two keys that nothing reads until the Verify change, and their check is written before the use is designed

---

### Who writes the kit's own copies of the new files that setup writes?

> A run of setup after the release, in a pull request of its own

**Why:** recommendation: Setup is the tool under test here: its first run on the kit is the best check of it, and it keeps the review of this change to the flow. My judgement, not researched.

**Not chosen:**

- This change writes the kit's own copies: Sorting every text file of the kit is a large job inside an already large change

---

### How should the Build phase be staged?

> Trouble as a branch, and a stage for the end

**Why:** recommendation: the whole-suite run you decided needs a home, and the docs pass is real work with its own writer and commit.

**Not chosen:**

- As today: The review card gave no con line
- Trouble as a branch: The review card gave no con line

---

### May the code writer depart from a decision in `decisions.md`?

> The owner's answers bind, the agent's choices are defaults

**Why:** It is important that the ledger clearly links this new decision made by the agent to the decision it overode.

**Not chosen:**

- Never: The review card gave no con line
- Always: The review card gave no con line

---

### What happens when the whole suite fails after the last slice?

> The build finds the slice and fixes it

**Why:** recommendation: fix slices exist already, for a bug in an earlier slice. Verify's one fix round stays free, and the report shows how often a scope misses.

**Not chosen:**

- The build stops for the owner: The review card gave no con line
- Verify takes it: The review card gave no con line

---

### Where must the whole test suite run, once each slice has a test scope?

> End of build and verify

**Why:** recommendation: the build catches an unpredicted regression while its writers are at hand, and verify's one fix round stays free for review findings.

**Not chosen:**

- Every slice: The review card gave no con line
- Verify only: The review card gave no con line
- Optional everywhere: The review card gave no con line

---

### Who defines what runs for a slice?

> A list, and the config runs it

**Why:** recommendation: a list from git is exact and cannot be forged, and a command from the config is one you have seen. The price is one new key per repo.

**Not chosen:**

- The test writer writes the command: The review card gave no con line

---

### Which commands run through the timing tool?

> Every command of `i2c.yaml`

**Why:** recommendation: one rule is easier to hold than two, and the log then proves every run of a check, not only of the tests.

**Not chosen:**

- None: The review card gave no con line
- The test commands only: The review card gave no con line

---

### Does each test state what it proves and what makes it fail?

> The scenario and `Fails when`

**Why:** recommendation: one line serves three of your questions: the right reason, coverage in both directions, and over-testing.

**Not chosen:**

- No: The review card gave no con line
- The scenario only: The review card gave no con line

---

### Which tests get a break check after the code is written?

> The tests of critical behaviours

**Why:** recommendation: the count says that the red check lets little through, so the cost is paid only where a miss hurts most.

**Not chosen:**

- Guard tests only: The review card gave no con line
- Every new test: The review card gave no con line

---

### What does the flow record against over-testing?

> Numbers, and two findings at verify

**Why:** Question: Is it possible to save the time it took to run the test command? We could redesign the workflow so the stages used our tool that just called the test scripts and monitored the time it took, and wrote it down in a log.

**Not chosen:**

- Nothing: The review card gave no con line
- Numbers in the build report: The review card gave no con line

---

### How does the flow test a rule?

> By its edges, and by a property test where the repo names a tool for it

**Why:** recommendation: the edges cost nothing new. A property test needs a tool, and only the repo knows whether it has one.

**Not chosen:**

- As any scenario: The review card gave no con line
- By its edges: The review card gave no con line

---

### What may the build do about a library?

> Add none

**Why:** recommendation: it is today's rule, made checkable. A model that invents a package name is a measured risk.

**Not chosen:**

- Depart with a record: The review card gave no con line
- Add freely: The review card gave no con line

---

### What form does the lasting part of the test strategy take in a repo?

> Both: the commands as keys in i2c.yaml, the rest as a document that i2c.yaml points to, and setup writes the first version

**Why:** recommendation: This was the recommendation in the review.

**Not chosen:**

- Keys in i2c.yaml only: Prose on what a seam catches and misses does not fit in a key
- A document only: No tool can read a command from it

---

### When a topic of Program design is switched off, does a new library or a new public interface still come to you?

> Your decisions still come to you: an off topic is decided by the agent alone, except a point of your five kinds (a new dependency, a public contract, a breaking change, a security trade-off, scope); a date library the repo lacks still comes to you with its sheet

**Why:** The rule that the owner's five kinds of decision stop the run holds at every autonomy, and a new library stays a question; answered in the Inbox on 2026-12-12 at 22:08 UTC

**Not chosen:**

- Off means no question at all: the agent picks a new library itself, writes it with its sheet into the Libraries section, and you see it only at the plan gate: Two standing rules change (a new library is a question; a new dependency stops the run at every autonomy), and with the plan gate off a new dependency enters with no look from you
- Only errors and layout and names can be switched off: the switches of interfaces and libraries go: Goes against your answer that each topic can be on or off, and undoes keys that are built: the config check, the step to version 5 and its record

---

### Does each topic of Program design have a switch in the config file?

> Yes: each topic is on or off in i2c.yaml, and the agent decides a topic that is off by itself, except a point of the owner's five kinds (a new dependency, a public contract, a breaking change, a security trade-off, scope), which still goes to the owner

**Why:** The owner answered the design flaw at S11 in the Inbox with: your decisions still come to you

**Not chosen:**

- No switch: every topic runs in each change: A repo cannot turn off a topic that it does not need

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| The fifth step changes only the line of the version | lost-data | The step rewrites the config file of a user's repo, so a fault there loses or corrupts the keys and comments of that file. | agent |
| The runner passes each test of the list as one argument | security | The test list holds file names read from git and from the plan, and the runner puts them into a command, so a crafted name could run a command of its own. | agent |
| The keys of the test list, the property tool and the test strategy document | public-contract | Each repo that uses the kit writes these keys into its own i2c.yaml, and the check script and setup rely on their form. | agent |
| Each topic of Program design has a switch | public-contract | The switches are keys that each repo writes into its own i2c.yaml, and the Idea phase relies on their form. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| How does a repo say how to run the test scope of a slice? | A new key in `i2c.yaml` | owner |
| Who breaks the code to check that a test of a critical behaviour can fail? | The code writer, as its last step | owner |
| How does setup write the first version of the test strategy document? | Setup drafts it from the repo, and you approve or correct it | owner |
| Are the timing tool and the test list of a slice one script or two? | One command runner: it runs each command of i2c.yaml by its key, logs the time, and builds and runs the test list of a slice | agent |
| Which skills run a command of i2c.yaml through the runner? | Every skill that runs one: build, commit, verify and the Idea phase | agent |
| Where does a command run, and what is logged, outside a run of the flow? | Through the runner, which prints the time and writes no log, because there is no run folder | agent |
| Where does a build keep its record, so that a build that stops early keeps it? | A record file in the run folder, beside the timing log, written after each part of a slice and at each stop; the final report reads both | agent |
| Where does the hand-back of a writer that needs a library go? | To the owner, as a question in the build with the sheet of the library check; a yes goes into the Libraries section of the plan before a fresh writer goes on | agent |
| What happens to the docs pass of the build in this change? | It stays as it is, inside the stage Whole suite and docs; the docs change replaces it later | agent |
| What name do the items (a) to (g) of a slice get? | Parts, as the reference of the build and the decided design call them | agent |
| In which block of i2c.yaml do the switches of the topics of Program design stand? | In the repo block, each optional and on when absent | agent |
| Who reads the test strategy document? | The Idea phase, for the seam map and the critical marks, and the test writer, for the stand-ins and the kinds of test | agent |
| Where does the ledger tool find a criterion of the project for a critical mark? | In a fixed section of the test strategy document, one line per criterion; the tool takes the document from i2c.yaml | agent |
| Which part finds the slice that broke a test when the whole suite fails at the end? | The command runner: it runs the failing tests at each code commit of the build, in a scratch worktree, and names the first commit where they fail | agent |
| How does a repo name its tool for property tests? | An optional key of i2c.yaml that names the tool, which the repo already has; present means the test writer writes property tests for a rule | agent |
| Test seam of the command runner: where do its tests go? | The runner run as a command on a scratch git repo, with a scratch i2c.yaml and a scratch run folder. Catches: the exit code it passes on, the line of the log, each argument of the built command, the test list of a slice, the slice it names after a failed suite, the numbers of the report. Misses: the time of a real suite, and the shell of another machine. Outside systems: git, real, on the scratch repo; the commands of the repo, small real commands that the test writes | agent |
| Test seam of the new keys of i2c.yaml: where do their tests go? | The config check run as a command on a scratch root. Catches: each finding on a new key, the switches of the topics, and the news line for a file of version 4. Misses: whether a skill reads the key. Outside systems: none | agent |
| Test seam of the migration step to version 5: where do its tests go? | The migration program run as a command on a scratch file of version 4. Catches: the written file, byte for byte, and a second run that changes nothing. Misses: a form of the file that no test holds. Outside systems: none | agent |
| Test seam of the version record: where do its tests go? | The record of version 5 under maintainer/fixtures/setup-version, read by the test of the version. Catches: a key or a file that setup writes, changed with no new version. Misses: whether the migration guide says the right thing. Outside systems: none | agent |
| Test seam of a criterion of the project in a critical mark: where do its tests go? | The ledger tool run as a command on a scratch run folder, beside a scratch repo with i2c.yaml and a test strategy document. Catches: a mark by a criterion of the document is accepted, and a name that is in neither list is refused. Misses: whether the session picks the right criterion. Outside systems: none | agent |
| Test seam of the text of the skills (the stages, the rules for a test, departures, the library hand-back, the break check, the fix slice, the record of a stopped build, the report, the Idea phase and setup): where do its tests go? | Each skill file and each example file, read by a test of the kit. Catches: a rule that is missing, or that stands in the wrong file. Misses: whether a session follows the rule. Outside systems: none | agent |
| Test seam of the stages in the reference of the build: where do its tests go? | The tree check run on a copy of the repo with one planted fault. Catches: a reference document that breaks the stage table, such as Trouble written as a stage. Misses: whether a sentence of the document is true. Outside systems: none | agent |
| Test seam of whether a session runs each command through the runner and follows the stages: where do its tests go? | Not proven by a test. A session that runs a command by hand leaves no line in the log, so the report shows a missing number, and verify reads the report | agent |
| Test seam of what setup's draft of the test strategy document says about a repo: where do its tests go? | Not proven by a test. The draft is a reading of a repo by a session; the owner's approval in setup catches a wrong line, and each line names the file it comes from. The template that setup drafts from is a file of the kit, read by a text test | agent |
| Who keeps the test strategy document current after setup drafts it? | Setup drafts it; Idea proposes an edit when a change brings something new, and the plan carries the edit | owner |
| The config file is now at version 4, not 2: does the plan still take version 5? | Yes: version 5 stands on version 4 of the workspace change, with a fifth step that changes only the line of the version | agent |
| The key guard now reads the record of the current version, not of version 1: does the seam of the version record change? | No: the record of version 5 holds the new keys and the hashes of the setup files, and the guard reads it as the current record | agent |

### How does a repo say how to run the test scope of a slice?

> A new key in `i2c.yaml`

**Why:** This should probably be a map or list, so that it is structured and not freeform text.

**Not chosen:**

- The scope after the test command: The review card gave no con line
- A full command in each slice block: The review card gave no con line

---

### Who breaks the code to check that a test of a critical behaviour can fail?

> The code writer, as its last step

**Why:** recommendation: The check asks whether a test can fail on a plausible bug, and the writer of the code knows the plausible bugs. The session's check of the failure reason, the same as for a guard test today, catches a break that only crashes the test. My judgement, not researched.

**Not chosen:**

- A fresh sub-agent after the code writer: One more sub-agent in each slice that has such a test, with its own brief, model size and failure rules

---

### How does setup write the first version of the test strategy document?

> Setup drafts it from the repo, and you approve or correct it

**Why:** Actually, can you research the topic of test strategies and come back to me so we can discuss what template/templates the SETUP should have access to

**Not chosen:**

- Setup asks you four questions, and writes your answers: Four more questions in setup, on facts that the repo already shows
- Setup writes the headings only, and you fill them in later: Until you fill it in, the Idea phase and the test writer read an empty document, as if the repo had none

---

### Are the timing tool and the test list of a slice one script or two?

> One command runner: it runs each command of i2c.yaml by its key, logs the time, and builds and runs the test list of a slice

**Why:** The test list never runs except through the timing, so one entry point keeps the rule that no agent writes a command in one place.

**Not chosen:**

- Two scripts: a timing tool, and a tool that prints the test list: Two tools read i2c.yaml and the run folder, and the session would join their output into a command, which an agent must not write

---

### Which skills run a command of i2c.yaml through the runner?

> Every skill that runs one: build, commit, verify and the Idea phase

**Why:** The owner answered every command of i2c.yaml; verify and the commit skill run the test and the check command too.

**Not chosen:**

- Only the build; the Verify change moves verify later: The runs of verify and of the commit skill stay out of the log, against the answer that every command runs through the tool

---

### Where does a command run, and what is logged, outside a run of the flow?

> Through the runner, which prints the time and writes no log, because there is no run folder

**Why:** The commit skill runs the check command outside a run too; one way to run a command keeps the skills simple.

**Not chosen:**

- As written, not through the runner: Two ways to run a command, and a skill must know which one applies

---

### Where does a build keep its record, so that a build that stops early keeps it?

> A record file in the run folder, beside the timing log, written after each part of a slice and at each stop; the final report reads both

**Why:** The timing log lives in the run folder by the decided design, and a resumed build runs on the same machine as its run folder; one place holds what the report reads.

**Not chosen:**

- A partial build-report.md in the change folder, committed at each stop: A commit at each stop, and the numbers of the report still need the timing log in the run folder

---

### Where does the hand-back of a writer that needs a library go?

> To the owner, as a question in the build with the sheet of the library check; a yes goes into the Libraries section of the plan before a fresh writer goes on

**Why:** A new dependency is an owner decision in the briefs today; the library check gives the owner the same sheet as in Program design, and the plan names the library before any writer adds it, so verify can compare the dependency files with the plan.

**Not chosen:**

- To a refine: the build stops as for a design flaw, and Program design settles the library: A refine and a new plan gate for one library, while a new dependency is already one of the five kinds of owner decision in a build

---

### What happens to the docs pass of the build in this change?

> It stays as it is, inside the stage Whole suite and docs; the docs change replaces it later

**Why:** The owner split the docs system into a later change, so this change keeps today's docs pass and only gives it its place in stage 5.

**Not chosen:**

- It moves to a stage of its own now, ready for the docs change: A stage with no new content, which the docs change would rewrite anyway

---

### What name do the items (a) to (g) of a slice get?

> Parts, as the reference of the build and the decided design call them

**Why:** The finding on extra levels inside the phases asks for one name per level; the reference and the decided flow use parts already.

**Not chosen:**

- Steps, as the slice-build skill calls them today: A step is also a numbered step of a skill, so the word names two levels

---

### In which block of i2c.yaml do the switches of the topics of Program design stand?

> In the repo block, each optional and on when absent

**Why:** How a project designs its code belongs to the project; an absent switch keeps today's behaviour, so the migration adds nothing.

**Kept:** The switches still stand in the repo block, each optional and on when absent; the narrowed switch decision changes only what an off topic still asks

**Not chosen:**

- In the global block, so that a workspace can set them for each repo below it: The global block holds the choices of the person (the Inbox, the autonomy, the models), while the topics of a design are a choice of the project

---

### Who reads the test strategy document?

> The Idea phase, for the seam map and the critical marks, and the test writer, for the stand-ins and the kinds of test

**Why:** The document holds the kinds of seam and the stand-ins, which only the Idea phase and the test writer decide on.

**Not chosen:**

- Also the code writer: The code writer picks no seam and writes no test, so the document adds only reading time to its brief

---

### Where does the ledger tool find a criterion of the project for a critical mark?

> In a fixed section of the test strategy document, one line per criterion; the tool takes the document from i2c.yaml

**Why:** The owner's answer puts the criteria in the document; a fixed section keeps them readable by a program until rules become structured data.

**Not chosen:**

- In a list key of i2c.yaml: The owner answered that the document lists the criteria, and a second place would split them

---

### Which part finds the slice that broke a test when the whole suite fails at the end?

> The command runner: it runs the failing tests at each code commit of the build, in a scratch worktree, and names the first commit where they fail

**Why:** The test runs are already the runner's job, and a scratch worktree leaves the working branch as it is, as the base-failure check of the build does today.

**Not chosen:**

- The session, by hand, with git commands: Many commands per run, a checkout that moves under the build, and a result that depends on the care of one session

---

### How does a repo name its tool for property tests?

> An optional key of i2c.yaml that names the tool, which the repo already has; present means the test writer writes property tests for a rule

**Why:** The decided design lists the property tool among the keys; a key that names a tool is the switch of its part, as for the other places and commands.

**Not chosen:**

- A line of the test strategy document: The decided design puts the commands and tools of the tests into i2c.yaml as keys, and the test writer would parse prose to find it

---

### Test seam of the command runner: where do its tests go?

> The runner run as a command on a scratch git repo, with a scratch i2c.yaml and a scratch run folder. Catches: the exit code it passes on, the line of the log, each argument of the built command, the test list of a slice, the slice it names after a failed suite, the numbers of the report. Misses: the time of a real suite, and the shell of another machine. Outside systems: git, real, on the scratch repo; the commands of the repo, small real commands that the test writes

**Why:** The kit tests each of its scripts as a command, as the seam map of the last change did for the ledger tool and the library check.

**Not chosen:**

- The functions of the runner, imported by the test: Misses what a skill gets: the exit code, the output and the log line of the command as it runs

---

### Test seam of the new keys of i2c.yaml: where do their tests go?

> The config check run as a command on a scratch root. Catches: each finding on a new key, the switches of the topics, and the news line for a file of version 4. Misses: whether a skill reads the key. Outside systems: none

**Why:** The kit tests the config check as a command today.

**Not chosen:**

- The functions of the config check, imported by the test: Misses the exit code and the lines that a session reads

---

### Test seam of the migration step to version 5: where do its tests go?

> The migration program run as a command on a scratch file of version 4. Catches: the written file, byte for byte, and a second run that changes nothing. Misses: a form of the file that no test holds. Outside systems: none

**Why:** The repo guide asks for a test on an old file for each step, and the kit tests the program as a command.

**Not chosen:**

- The step class, called by the test: Misses the write of the whole file, where a lost key or comment would show

---

### Test seam of the version record: where do its tests go?

> The record of version 5 under maintainer/fixtures/setup-version, read by the test of the version. Catches: a key or a file that setup writes, changed with no new version. Misses: whether the migration guide says the right thing. Outside systems: none

**Why:** The tests of the version exist and read each record; version 5 adds one.

**Not chosen:**

- No test: the reviewer checks the record: The rule of the repo guide on the version would rest on review alone

---

### Test seam of a criterion of the project in a critical mark: where do its tests go?

> The ledger tool run as a command on a scratch run folder, beside a scratch repo with i2c.yaml and a test strategy document. Catches: a mark by a criterion of the document is accepted, and a name that is in neither list is refused. Misses: whether the session picks the right criterion. Outside systems: none

**Why:** The kit tests the ledger tool as a command, and the mark is written by the tool.

**Not chosen:**

- The text of LEVELS.md only: Misses the refusal of a criterion that the document does not list

---

### Test seam of the text of the skills (the stages, the rules for a test, departures, the library hand-back, the break check, the fix slice, the record of a stopped build, the report, the Idea phase and setup): where do its tests go?

> Each skill file and each example file, read by a test of the kit. Catches: a rule that is missing, or that stands in the wrong file. Misses: whether a session follows the rule. Outside systems: none

**Why:** The kit tests its skill text this way today, and the seam map of the last change had the same row.

**Not chosen:**

- A trial build of a scratch change by a session: A session costs a model run per test, and its result varies from run to run

---

### Test seam of the stages in the reference of the build: where do its tests go?

> The tree check run on a copy of the repo with one planted fault. Catches: a reference document that breaks the stage table, such as Trouble written as a stage. Misses: whether a sentence of the document is true. Outside systems: none

**Why:** The stage table lives in the tree check, and the kit tests the tree check this way today.

**Not chosen:**

- A text test of the reference document only: Misses the check that guards each later edit of the document

---

### Test seam of whether a session runs each command through the runner and follows the stages: where do its tests go?

> Not proven by a test. A session that runs a command by hand leaves no line in the log, so the report shows a missing number, and verify reads the report

**Why:** What a session does is not code of the kit; the text tests prove the rule stands, and the log makes a breach visible.

**Not chosen:**

- A trial build by a session, checked against its log: A session costs a model run per test, and its result varies from run to run

---

### Test seam of what setup's draft of the test strategy document says about a repo: where do its tests go?

> Not proven by a test. The draft is a reading of a repo by a session; the owner's approval in setup catches a wrong line, and each line names the file it comes from. The template that setup drafts from is a file of the kit, read by a text test

**Why:** The owner chose a draft that the owner approves; the review is the check of the content, and the text tests hold the template and the step of setup.

**Not chosen:**

- A trial run of setup on a scratch repo, checked against a known document: A session costs a model run per test, and its draft varies from run to run

---

### Who keeps the test strategy document current after setup drafts it?

> Setup drafts it; Idea proposes an edit when a change brings something new, and the plan carries the edit

**Why:** recommendation: The research reads a test strategy as the policy of a product, and the test approach as its tailoring for one project; the seam map is that tailoring, so it is where a gap in the policy shows. Source: the first research note of this run, section 1, from a secondary source.

**Not chosen:**

- Setup drafts it, and only setup changes it: The document goes stale as the repo grows, unless you remember to run setup again
- Idea drafts it on the first run that finds none, and keeps it current; setup does nothing: The first change of a repo pays for the draft, and it replaces your answer that setup drafts it

---

### The config file is now at version 4, not 2: does the plan still take version 5?

> Yes: version 5 stands on version 4 of the workspace change, with a fifth step that changes only the line of the version

**Why:** The order of the changes foresaw it: the wider research rule took version 3 and the workspace change version 4, so this change takes 5. The fourth step changes no key, so the fifth step stays a change of the number alone.

**Not chosen:**

- No: wait for another change to take version 5 first: Nothing waits for version 5, and the owner asked to write after the workspace merge

---

### The key guard now reads the record of the current version, not of version 1: does the seam of the version record change?

> No: the record of version 5 holds the new keys and the hashes of the setup files, and the guard reads it as the current record

**Why:** The guard compares the accepted keys with the record of the current version, so a record of version 5 is exactly what the seam of the version record asks for.

**Not chosen:**

- Yes: add a guard of its own for the new keys: A second guard tests what the current-record guard tests already

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Where does the script of the command runner live? | skills/slice-build/runner.py; the other skills name it as the runner in the folder of the slice-build skill | agent |
| What form does the timing log take? | One JSON object per line in commands.jsonl in the run folder: the time, the key, the words of the command, the stage, the slice, the commit, the exit code, the seconds and the count of tests | agent |
| In what form does a test name its scenario and its Fails when line? | Two plain lines in a comment or in the docstring of the test, before its first statement: Scenario: <name of the scenario in the spec> and Fails when: <the wrong behaviour> | agent |
| What form does the key for a list of tests take? | A map: command, a list of the words of the command, run with no shell; each, path or folder, for how one test file becomes an argument (path when absent) | agent |
| What are the names of the new keys of i2c.yaml? | repo.commands.test_scope; repo.property_tool; repo.test_strategy; repo.program_design with interfaces, libraries, errors and layout_and_names | agent |
| What does the step of the migration program to version 5 do? | It changes only the line of the version, as the second step does: every new key is optional, and an absent key keeps the behaviour of today | agent |
| What form does the record of a build take in the run folder? | build-record.md with the headings of the build report; the session adds each item as it happens, and the report is written from it and from the numbers of the runner | agent |
| How does the code writer restore the code after it breaks it for the break check? | It copies the file outside the repo before the break, runs the test, puts the copy back and compares the two, because its code is not committed yet | agent |
| How does the code writer know which tests get the break check? | The session lists them in the brief: each test whose Scenario line names a scenario of a requirement that holds a critical mark | agent |
| How does a departure from a choice of the agent reach the ledger? | The writer's report gets a section Departures: the decision in the words of decisions.md, the new choice and why. The session runs ledger.py replace with --phase build and --by agent for each, and prints decisions.md again before the code commit, which carries both files | agent |
| What does a writer do when it cannot keep an answer of the owner? | It stops and hands it back as an owner decision; the session asks the owner, and an answer that changes the decision replaces the entry by the owner | agent |
| How do the writers run the test list, and how does a test writer add to it? | Both briefs give the runner line of the slice as the test command. The test writer's report names each test file it adds to the list; the session passes them to the runner with --add and keeps them in build-record.md for a resume | agent |
| What does the stage table of the tree check hold for Build, and what becomes of Trouble? | Build: Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off, each always run. Trouble leaves the table and ONLY_WHEN; build.md keeps it as a section after the stages, which the stage list does not link | agent |
| What becomes of the open note on the missing test strategy document in the reference of the Idea phase? | The note goes, and so does the rule of the tree check that asks for it; the stage Architecture design of idea.md names the document as what the seam map reads | agent |
| How does the runner tell its own refusal from a failure of the command it runs? | Its own refusal exits 125 with one line on stderr that starts with runner:, and it runs nothing; otherwise it exits with the exit code of the command | agent |
| How does the ledger tool read the criteria of the project? | critical add takes --criterion as one of the four or as a name listed under the heading Criteria of a critical behaviour of the document that repo.test_strategy names; another name exits 1 with the list it accepts | agent |
| What does setup draft the test strategy document from? | One template, plus a short worked example for each kind of repo | owner |
| If setup gets worked examples, which kinds of repo get one in the first version? | All eight kinds of the research: those four, plus a library, a command-line tool, a frontend app and a data pipeline | owner |
| What path does setup propose for the test strategy document? | docs/test-strategy.md, which the owner may change; repo.test_strategy holds the path | agent |
| What columns does the table of the kinds of test in the template have? | Kind, Runs against (one process, local resources, a deployed system), Where the tests are, Catches, Misses, Costs | agent |
| Where do the template and the worked examples live, and what are they named? | The template at examples/test-strategy.md, and one file per kind in examples/test-strategy/: web-service.md, infrastructure-as-code.md, configuration-language.md, agent-kit.md, library.md, command-line-tool.md, frontend-app.md, data-pipeline.md | agent |
| What form does a worked example take? | The four headings of the template in the same order, the kinds of test as a table with the six columns, about 40 lines, plain lines with no quote and no link; the research notes stay with the change as its evidence | agent |
| How does setup pick the worked example for a repo? | Setup names the kind of the repo from its files, reads the example of each kind that fits (several for a mixed repo), and names the kinds that it read when it shows the draft to the owner | agent |
| Which candidates for the project's own criteria of a critical behaviour does the template name? | An irreversible or destructive operation, availability, safety, privacy, and accessibility for a repo with a user interface; setup proposes one where the repo shows it | agent |
| How does an edit that Idea proposes for the test strategy document wait until the plan? | One question for each gap, all in one message, at Architecture design; an edit that you accept waits as a capture in captures/ of the run folder, and the write stage writes it into the document in the plan commit, as a kept rule does; with no document in the repo, no question | agent |
| What does the worked example for a frontend app say about visual regression? | Only what the docs say: visual regression compares each screenshot with a stored one, and axe-core finds about 57% of accessibility issues, so a person checks the rest | owner |
| What happens when a test of a critical behaviour stays green after the code writer breaks the code as its Fails when line says? | It is a failed check of the slice: the session starts a fresh test writer with the break and its output, as after a failed red check, and the correction is a new tests commit; the code writer's code stays uncommitted until the test is red on the break | agent |
| Does the record of version 5 hold a hash of the test strategy template and of the worked examples? | No: setup drafts the document from them and copies neither, so the record holds the new keys and the hashes of the files that setup copies, as today | agent |
| How does the check of the ledger treat a mark whose criterion is one of the project? | The record of such a mark holds criterion_from, the path of the document it came from; check accepts a criterion outside the four only with that field, and reads no document | agent |

### Where does the script of the command runner live?

> skills/slice-build/runner.py; the other skills name it as the runner in the folder of the slice-build skill

**Why:** The skills already name a script by the folder of another skill, as the config check in the folder of the setup skill; the build is the main caller.

**Not chosen:**

- A new skill folder of its own, with a SKILL.md: A new skill shows in the list of every session, for a script that only skills call

---

### What form does the timing log take?

> One JSON object per line in commands.jsonl in the run folder: the time, the key, the words of the command, the stage, the slice, the commit, the exit code, the seconds and the count of tests

**Why:** The report reads the log by program; JSON lines take any text and a new field without breaking a reader, with the standard library.

**Not chosen:**

- One tab-separated line per run in commands.log: A command or a stage name can hold a tab, and a later field needs a new column in every reader

---

### In what form does a test name its scenario and its Fails when line?

> Two plain lines in a comment or in the docstring of the test, before its first statement: Scenario: <name of the scenario in the spec> and Fails when: <the wrong behaviour>

**Why:** The decided design says that each test names them; plain lines in any comment form let a program find them in every language, for the numbers of the report now and for the checks of verify later.

**Not chosen:**

- A file beside the tests in the change folder that maps each test to its two lines: The file leaves with the change, so a later reader of the test does not see why it exists, and it drifts from the tests

---

### What form does the key for a list of tests take?

> A map: command, a list of the words of the command, run with no shell; each, path or folder, for how one test file becomes an argument (path when absent)

**Why:** The owner's note on the key asks for a map or a list, not free text; a list of words with no shell passes each test as one argument, which the critical mark on the runner asks for.

**Not chosen:**

- A string with a placeholder, such as python3 -m unittest {tests}, run through the shell with each name quoted by the runner: Free text with a small template language, against the owner's note on the key; and the safety of the command rests on the quoting of the runner

---

### What are the names of the new keys of i2c.yaml?

> repo.commands.test_scope; repo.property_tool; repo.test_strategy; repo.program_design with interfaces, libraries, errors and layout_and_names

**Why:** A command stands under repo.commands, a place stands under repo, as CONFIG.md sorts the keys today; program_design names the level whose topics it switches.

**Not chosen:**

- One new block repo.tests that holds scope, property_tool and strategy: The list of tests is a command and belongs with the other commands, and a new block holds keys that the Verify change adds to commands too

---

### What does the step of the migration program to version 5 do?

> It changes only the line of the version, as the second step does: every new key is optional, and an absent key keeps the behaviour of today

**Why:** An absent list of tests runs the whole suite, an absent switch of a topic is on, and an absent document or property tool means the repo has none, so a file of version 4 needs only its version raised.

**Not chosen:**

- It writes each new key with its default: It adds lines that change nothing, and it would have to invent a path for the test strategy document

---

### What form does the record of a build take in the run folder?

> build-record.md with the headings of the build report; the session adds each item as it happens, and the report is written from it and from the numbers of the runner

**Why:** The items are prose (an assumption with its question, a bug with its repro); Markdown under the report's own headings lets the report copy them, and a resume reads it as it is.

**Not chosen:**

- A JSON lines file that a new command of the runner writes: A command for each kind of item, while only the session writes these items and only the report reads them

---

### How does the code writer restore the code after it breaks it for the break check?

> It copies the file outside the repo before the break, runs the test, puts the copy back and compares the two, because its code is not committed yet

**Why:** The guard check restores with git checkout because its code was committed before the change; the code of a new behaviour is not, so a checkout would wipe it.

**Not chosen:**

- The break check runs after the code commit, and the file is restored with git checkout: The code writer has ended at the code commit, so a second writer would be needed, against the owner's answer

---

### How does the code writer know which tests get the break check?

> The session lists them in the brief: each test whose Scenario line names a scenario of a requirement that holds a critical mark

**Why:** The session holds the marks and the test writer's report, which maps each test to its scenario, so it can name the tests once.

**Not chosen:**

- The code writer finds them itself from decisions.md and the specs: Each writer reads the marks again, and two writers can read them differently

---

### How does a departure from a choice of the agent reach the ledger?

> The writer's report gets a section Departures: the decision in the words of decisions.md, the new choice and why. The session runs ledger.py replace with --phase build and --by agent for each, and prints decisions.md again before the code commit, which carries both files

**Why:** The ledger tool already replaces an entry with --phase build and links the new entry to the old one, and decisions.md has a section for the changes of the build; only the session writes the ledger.

**Not chosen:**

- The writer edits decisions.md itself: A writer commits nothing and writes no ledger, and decisions.md is printed from the ledger, so a hand edit is lost at the next print

---

### What does a writer do when it cannot keep an answer of the owner?

> It stops and hands it back as an owner decision; the session asks the owner, and an answer that changes the decision replaces the entry by the owner

**Why:** The owner answered that the owner's answers bind and the agent's choices are defaults; the ledger tool already refuses to replace an answer of the owner by the agent.

**Not chosen:**

- It departs and reports it, as for a choice of the agent: The owner's answers bind, so a writer that changes one by itself breaks the owner's answer on departures

---

### How do the writers run the test list, and how does a test writer add to it?

> Both briefs give the runner line of the slice as the test command. The test writer's report names each test file it adds to the list; the session passes them to the runner with --add and keeps them in build-record.md for a resume

**Why:** No agent writes a command, so the writers get the runner line; the record in the run folder holds what a resumed build needs.

**Not chosen:**

- The test writer writes its additions into the May affect line of the slice block: The slice block is a plan commit, and an edit of the plan in the build needs a ledger entry each time

---

### What does the stage table of the tree check hold for Build, and what becomes of Trouble?

> Build: Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off, each always run. Trouble leaves the table and ONLY_WHEN; build.md keeps it as a section after the stages, which the stage list does not link

**Why:** The owner's answer on the stages; the stage map picture of the build is drawn again with six stages.

**Not chosen:**

- Trouble stays in the table as a stage that runs only when: The owner decided that Trouble is a branch from any part, not a stage

---

### What becomes of the open note on the missing test strategy document in the reference of the Idea phase?

> The note goes, and so does the rule of the tree check that asks for it; the stage Architecture design of idea.md names the document as what the seam map reads

**Why:** This change adds the document, so the open note is false after it.

**Not chosen:**

- The note stays until the docs change: The note would say a document is missing that this change adds

---

### How does the runner tell its own refusal from a failure of the command it runs?

> Its own refusal exits 125 with one line on stderr that starts with runner:, and it runs nothing; otherwise it exits with the exit code of the command

**Why:** 125 is the code that git bisect reserves for a run that cannot test, and test commands seldom use it; the prefix names the source.

**Not chosen:**

- Its own refusal exits 2: Many test commands exit 2 for a usage error, so a session could not tell the two apart

---

### How does the ledger tool read the criteria of the project?

> critical add takes --criterion as one of the four or as a name listed under the heading Criteria of a critical behaviour of the document that repo.test_strategy names; another name exits 1 with the list it accepts

**Why:** One field for the criterion keeps decisions.md and the lint as they are; the tool finds i2c.yaml at the root of the repo it runs in.

**Not chosen:**

- A new option --project-criterion beside --criterion: Two options for one field, and a mark by a criterion of the project would print in another place than the four

---

### What does setup draft the test strategy document from?

> One template, plus a short worked example for each kind of repo

**Why:** recommendation: The examples carry the part that differs by kind of repo, and the template keeps the one shape. The research recommends a first and the examples later; I differ, because a draft for an infrastructure repo or a CUE model is where a guide line helps least. Source: the research note of this run, sections 3 and 6.

**Not chosen:**

- One template: the four sections, each with a short guide to what setup looks for: Setup must know by itself what an infrastructure repo or a CUE model tests, or the guide lines grow long to cover each kind
- One template per kind of repo: Setup must sort the repo first, a mixed repo such as a service with its Terraform fits none, the shape differs between repos, and up to eight files must agree

---

### If setup gets worked examples, which kinds of repo get one in the first version?

> All eight kinds of the research: those four, plus a library, a command-line tool, a frontend app and a data pipeline

**Why:** I want all because i have the need for all of them. please research each

**Not chosen:**

- Four: a web service with a database, infrastructure as code, a model in a configuration language such as CUE, and a kit of text and scripts for agents: A library, a command-line tool, a frontend or a pipeline is drafted from the template alone until an example is added

---

### What path does setup propose for the test strategy document?

> docs/test-strategy.md, which the owner may change; repo.test_strategy holds the path

**Why:** The document is a strategy, not a how-to; a path of its own leaves a TESTING.md of the repo as it is.

**Not chosen:**

- TESTING.md at the root of the repo: Many repos keep a TESTING.md for contributors that says how to run the tests, and setup must not take it over

---

### What columns does the table of the kinds of test in the template have?

> Kind, Runs against (one process, local resources, a deployed system), Where the tests are, Catches, Misses, Costs

**Why:** Google sorts tests by what they run against, apart from their scope (the research note, section 2), and the seam map needs where the tests are.

**Not chosen:**

- Kind, Catches, Misses, Costs: Leaves out what a test touches, which decides its speed and its stand-ins, and where a new test goes

---

### Where do the template and the worked examples live, and what are they named?

> The template at examples/test-strategy.md, and one file per kind in examples/test-strategy/: web-service.md, infrastructure-as-code.md, configuration-language.md, agent-kit.md, library.md, command-line-tool.md, frontend-app.md, data-pipeline.md

**Why:** Setup already reads the examples folder of the plugin for i2c.yaml, the OpenSpec config, the project rules and the verify rules (skills/setup/SKILL.md, line 13).

**Not chosen:**

- In the folder of the setup skill, beside CONFIG.md: Setup names every file that it copies or reads as examples/ of the plugin today, and a skill folder holds the text that an agent follows

---

### What form does a worked example take?

> The four headings of the template in the same order, the kinds of test as a table with the six columns, about 40 lines, plain lines with no quote and no link; the research notes stay with the change as its evidence

**Why:** Setup reads an example for its kinds of test and stand-ins and copies none of it, and a text test reads the same headings and columns as in the template. The eight drafts differ in form (one uses lists, one adds a source column, one leaves two sections out), so the form must be fixed.

**Not chosen:**

- The same form with a list of source links at the end: Links in a file of the kit go stale, and the notes rest partly on model summaries of pages, so a quote could be wrong; the evidence of the change keeps the sources

---

### How does setup pick the worked example for a repo?

> Setup names the kind of the repo from its files, reads the example of each kind that fits (several for a mixed repo), and names the kinds that it read when it shows the draft to the owner

**Why:** A fact is the agent's to look up; a service with its Terraform reads two examples, and the owner corrects the draft anyway.

**Not chosen:**

- Setup asks the owner for the kind of the repo first: One more question in setup, for a fact that the files of the repo show in most repos

---

### Which candidates for the project's own criteria of a critical behaviour does the template name?

> An irreversible or destructive operation, availability, safety, privacy, and accessibility for a repo with a user interface; setup proposes one where the repo shows it

**Why:** Most of the eight notes name a destructive operation and availability, several name privacy, and the frontend note adds accessibility, checked with a tool such as axe-core.

**Not chosen:**

- The four of the first choice, with no accessibility: A sign-in form that a keyboard user cannot reach would get no critical mark, while the research for the frontend example names that case

---

### How does an edit that Idea proposes for the test strategy document wait until the plan?

> One question for each gap, all in one message, at Architecture design; an edit that you accept waits as a capture in captures/ of the run folder, and the write stage writes it into the document in the plan commit, as a kept rule does; with no document in the repo, no question

**Why:** It follows the way a kept rule waits (skills/grilling/KEEP.md, The capture), so the owner reviews the edit in the plan with the change that caused it.

**Not chosen:**

- The session edits the document in the checkout at once: During the grill the session writes only the run folder, and the edit would reach the repo with no plan gate

---

### What does the worked example for a frontend app say about visual regression?

> Only what the docs say: visual regression compares each screenshot with a stored one, and axe-core finds about 57% of accessibility issues, so a person checks the rest

**Why:** recommendation: It keeps every line of the example on a source, and it still tells the reader that a person checks what the tools do not. Source: the check of the frontend note and its second pass in the evidence of this change.

**Not chosen:**

- Also say that visual regression misses some visual problems, as my judgement with no source: One line of the example rests on no source, which the new research rule is meant to stop
- Leave visual regression out of the example: A frontend repo with screenshot tests finds no row for them

---

### What happens when a test of a critical behaviour stays green after the code writer breaks the code as its Fails when line says?

> It is a failed check of the slice: the session starts a fresh test writer with the break and its output, as after a failed red check, and the correction is a new tests commit; the code writer's code stays uncommitted until the test is red on the break

**Why:** The red check already has this road for a test that does not fail for the right reason, and the test lock keeps the code writer off the tests.

**Not chosen:**

- The code writer corrects the test itself: The code writer may not change a test: the test lock refuses any change to a committed test
- It goes into the report as a lead, and the slice closes: A test of a critical behaviour that cannot fail stays in the repo, which is the one gap the break check exists to close

---

### Does the record of version 5 hold a hash of the test strategy template and of the worked examples?

> No: setup drafts the document from them and copies neither, so the record holds the new keys and the hashes of the files that setup copies, as today

**Why:** The record guards the files that setup copies into a repo, so that a copy in a repo can be told apart from a newer one; a draft that the owner corrects is no copy.

**Not chosen:**

- Yes: a change to the template or an example raises the version: Each correction of an example would raise the config version and add a migration step, though no repo holds a copy of the example

---

### How does the check of the ledger treat a mark whose criterion is one of the project?

> The record of such a mark holds criterion_from, the path of the document it came from; check accepts a criterion outside the four only with that field, and reads no document

**Why:** A ledger is a record: its check must pass after the document changes, and critical add already checked the name against the document when it wrote the mark.

**Not chosen:**

- check reads the document of the repo each time and accepts only the names it lists now: An archived ledger fails its check once the document drops or renames a criterion, and check would need the repo beside every ledger

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | By capability, in twelve slices: the eleven slices of the first cut, and slice 12: Idea keeps the test strategy document current, so a seam row or a critical mark that the document does not cover opens one question to add it, and the write stage writes the edit into the plan | agent |
| Which slice holds the two findings at verify: a test that names no scenario, and two tests with the same Fails when line? | Slice 5, the rules for a test: the verify skill gets the two findings beside the Scenario and Fails when lines they read | agent |

### How is the change cut into slices?

> By capability, in twelve slices: the eleven slices of the first cut, and slice 12: Idea keeps the test strategy document current, so a seam row or a critical mark that the document does not cover opens one question to add it, and the write stage writes the edit into the plan

**Why:** Your answer that Idea proposes an edit adds one capability with its own scenario, and it builds on the document that slice 9 makes.

**Not chosen:**

- The eleven slices of the first cut, with the rule of Idea folded into slice 9: Slice 9 already holds the template, the draft of setup, the readers, the criteria and the open note; with the rule of Idea it would touch both setup and Idea, and its writer would hold too much

---

### Which slice holds the two findings at verify: a test that names no scenario, and two tests with the same Fails when line?

> Slice 5, the rules for a test: the verify skill gets the two findings beside the Scenario and Fails when lines they read

**Why:** The two findings read the Scenario and Fails when lines that slice 5 adds, so they belong in the same slice, and no other slice of the cut held them.

**Not chosen:**

- The Verify change, later: Your answer on over-testing gave verify the two findings now, and the lines that they read come with this change; a later change would leave the lines unchecked until then
