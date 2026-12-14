# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### On which passes do the two lead tools run: coverage of changed lines and planted bugs?

> Both once per change, on the first pass, over the whole diff

**Doubt:** Lines that a fix round adds are never measured for coverage, so a fix round's untested branch goes unseen.

### What does the decisions check hold the code to?

> The owner's answers, and each choice of the agent that the code departs from with no entry in the ledger that replaces it

**Doubt:** A reader may judge a small, sensible departure from a choice of the agent as a finding, and start a fix round nobody needed.

### Where does the brief of the smell reader live?

> In the code-review skill, as a second brief beside the standards brief; verify starts each as its own reader, and a review outside verify runs both

**Doubt:** A code review outside verify grows by three lists and gets slower, which an owner who asks for a quick review may not want.

### Where do the two new tools live?

> Both in skills/slice-build/, beside runner.py: findings.py and debt.py

**Doubt:** The later debt skill must move debt.py into its own folder, which changes its path in every verify text that names it.

### What does the count rule count?

> The findings of the change in the last full pass; leads and items outside the change do not count

**Doubt:** A full pass with few findings of the change but many items outside it may still point at a diff that the scoped pass reads too narrowly.

### S1, a closed slice, added three word tests of skills/verify/SKILL.md: how do they leave the suite?

> S7 deletes them, as it rewrites the verify skill, and S1 keeps its block and its tasks

**Doubt:** The three tests were part of S1's delivery, and a reader of the plan may expect a fix of a closed slice to stand in a slice of its own.

### S5 and S10 change code and skill text, and the test writer of a slice built tests first maps each scenario that it delivers to a test: where do their scenarios of skill text go?

> Two new slices of text only: S12, setup's three questions and their lines in the guide's section of version 7, after S5; S13, up to three fix rounds with a docs writer, after S7 and S10

**Doubt:** Splitting the guide's section of version 7 between S5 and S12 may leave the section half written between the two slices.

### Where does the project of a debt entry come from?

> The debt tool takes the folder name of the main checkout, the word the Inbox uses for the project

**Doubt:** A repo whose folder name differs from its name on the git host shows a project name that a reader of an issue may not know.

### How does the thread of the run reach a debt entry?

> The session passes the thread id and the thread name to the record tool and the debt tool as two options; the record tool passes them on and writes them into no file of the repo

**Doubt:** A reader that leaves the two options out writes an entry with no thread, and nothing refuses it, because a run with Plannotator off has none.

## Changed in the build

### Where do the tests of the part The skill texts go?

- **Before:** the text tests of maintainer/ that read the skill files
- **Now:** Not proven by a test: verify's reader checks each rule of the skill texts against its spec
- **Decided by:** rule

### S1, a closed slice, added three word tests of skills/verify/SKILL.md: how do they leave the suite?

- **Before:** A fix slice S12 of text only deletes them, and S1 keeps its block and its tasks
- **Now:** S7 deletes them, as it rewrites the verify skill, and S1 keeps its block and its tasks
- **Decided by:** agent

### Which files count as living docs for the two docs checks by machine, now that two test files name a retired name on purpose?

- **Before:** Which files count as living docs for the two docs checks by machine?: Every tracked text file of the repo, except the records: the archive of changes, the ADR folder, the changelog and the change folder itself
- **Now:** Every tracked text file of the repo, except the records (the archive of changes, the ADR folder, the changelog, the change folder) and each file that matches repo.commands.test_files
- **Decided by:** owner

### How is the change cut into slices?

- **Before:** Fourteen slices, as built: S1 a pass records a failed test run, logged at a stage of verify, and a lead that lands in the debt log; S2 the debt log in full; S3 the finding records and the count rule; S4 the docs checks by machine; S5 the four keys and config version 7; S6 the runner runs the three commands with the base for two; S7 the stages, the mechanical sub-agent and the readers of verify; S8 the smell reader; S9 the lead tools and the examples of the docs; S10 the route and the outcome of a record; S11 the decisions reader and the criterion changed-decision; S12 setup's three questions, in text only; S13 up to three fix rounds with a docs writer, in text only; S14 the template of the verify rules holds only the rules of a repo, in text only
- **Now:** Fourteen slices, as built: S1 a pass records a failed test run, logged at a stage of verify, and a lead that lands in the debt log; S2 the debt log in full; S3 the finding records and the count rule; S4 the docs checks by machine; S5 the four keys and config version 7; S6 the runner runs the three commands with the base for two; S7 the stages, the mechanical sub-agent and the readers of verify; S8 the smell reader; S9 the lead tools and the examples of the docs; S10 the route and the outcome of a record; S11 the decisions reader and the criterion changed-decision; S12 setup's three questions, in text only; S13 up to three fix rounds with a docs writer, in text only; S14 the template of the verify rules holds only the rules of a repo, in text only
- **Decided by:** agent

### How does the record tool take a change that the owner asks for at the result gate?

- **Before:** A record of the kind finding on the last pass, with the check result_gate, which cites the owner's comment, and counts like any finding
- **Now:** A record of the kind finding on the last pass, with the check result_gate, which cites the owner's comment, counted like any finding, for a change to code or tests only; a change to a doc is made at once with no record
- **Decided by:** owner

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| How do the passes after the first one run? | Scoped: the mechanical checks in full; the reading checks read only the commits since the last pass | owner |
| How many fix rounds may verify run by itself? | Up to three, then the owner: after the third round each open finding is a question, and the owner's answer starts the next round | owner |
| Should a decision that the build changed bring you to the result gate? | For Product and Architecture: a changed decision of those levels opens the gate; a changed Program design choice is only listed | owner |
| When is the pass after a fix round a full one? | By count: full when the last full pass found three or more findings, scoped otherwise | owner |
| How does the flow measure coverage? | By claims, and changed lines as a lead: verify reads the changed lines that no test ran; no threshold | owner |
| Should verify also plant small bugs by machine, to find cases that no test covers? | Yes, at verify, as leads: once per change, where the repo names a tool for it | owner |
| What tells the docs writer where the docs need work? | The four lists, and two checks by machine at verify: verify fails when a retired name still stands in a living doc, and when a link points to a removed doc | owner |
| Who corrects a docs finding in the fix round? | A docs writer: a fresh one, with the lists of the plan | owner |
| What happens to something a verify reader finds outside the change? | An entry in the debt log, and the report lists it under its own heading; it starts no fix round and does not stop verify from passing | owner |
| How far outside the change may a verify reader look? | What it reads anyway: each reader reports what it meets in its own reading, and the smell reader reads each file the diff touches in full | owner |
| Which lists of code smells and anti-patterns does the new smell check use? | Fowler's whole list, test smells and security weaknesses | owner |
| What does a smell in the change itself do? | A lead, except a security weakness, which is a finding that the fix round fixes | owner |
| Which leads of the change go into the debt log? | Every lead, when verify finds it; its entry closes when a fix lands or you drop it | owner |
| Where does the debt log live? | It exists in the <home>/<project>/tech-debt.yaml | owner |
| Does each finding record say why it is a finding? | Always: one sentence on how this place breaks what it cites | owner |
| On which passes do the two lead tools run: coverage of changed lines and planted bugs? | Both once per change, on the first pass, over the whole diff | agent |
| What does the decisions check hold the code to? | The owner's answers, and each choice of the agent that the code departs from with no entry in the ledger that replaces it | agent |
| Does this change run the examples of the docs, where a repo names a command for it? | Yes, in this change: a mechanical check on every pass, where the repo names the command | agent |
| Is the debt skill part of this change? | Its own small change, after the Ship change | owner |
| Does a finding that you keep after the third fix round go into the debt log? | Yes: it gets a debt entry that names its finding record | owner |
| Which folder holds the debt log? | <home>/.i2c/debt/<project>/debt.yaml, a debt folder beside runs and research | owner |
| How does the debt log keep the entries that are closed? | A second file beside the log: closing an entry moves it to debt.archive.yaml in the same call; the log holds only open entries | owner |
| Which types of debt does the log know? | Four types, one for each sort that verify finds: security, code, test and docs | owner |
| How does an existing repo get the three new commands? | Setup asks: one question for each of the three commands, with none as an answer, recommending a command the repo already shows; a migration from version 6 asks the same three | owner |
| Does the retired-name check read a main spec that a delta of the change modifies? | No: such a spec is skipped, because the archive rewrites it from the delta | agent |
| Does a lead in the report still hold the criterion open-finding of the result gate? | Yes, as today: the owner sees the leads of the change at the gate | agent |
| Which files count as living docs for the two docs checks by machine, now that two test files name a retired name on purpose? | Every tracked text file of the repo, except the records (the archive of changes, the ADR folder, the changelog, the change folder) and each file that matches repo.commands.test_files | owner |
| What does each debt entry say about where it came from? | The project and the thread of the run, its id and its name, beside the commit and the change | owner |

### How do the passes after the first one run?

> Scoped: the mechanical checks in full; the reading checks read only the commits since the last pass

**Why:** recommendation: a scoped pass checks what the fix changed, which is the only new risk.

**Not chosen:**

- In full: every check again, on the whole diff: A fresh full read always finds one more thing, so the loop does not end

---

### How many fix rounds may verify run by itself?

> Up to three, then the owner: after the third round each open finding is a question, and the owner's answer starts the next round

**Why:** recommendation: With scoped passes the findings shrink each round, so three is enough for a loop that converges. The cap stops one that does not.

**Not chosen:**

- One, then the owner, as today: Verify stops after one round, and nothing says who starts it again
- Until a pass is clean, with no cap: A loop that does not converge never ends

---

### Should a decision that the build changed bring you to the result gate?

> For Product and Architecture: a changed decision of those levels opens the gate; a changed Program design choice is only listed

**Why:** recommendation: Those levels decide what the change is. Where a file lives is a choice the build is allowed to improve without the owner's look.

**Not chosen:**

- No: the change is listed, and the gate opens only for today's reasons: A changed decision on what the change is passes unseen
- Always: any changed decision opens the gate: A file moved by the build stops the run for a look

---

### When is the pass after a fix round a full one?

> By count: full when the last full pass found three or more findings, scoped otherwise

**Why:** recommendation: one number that the report already holds, and no judgement; the threshold is a value a repo can change.

**Not chosen:**

- Never: every pass after the first is scoped: Loses the full passes that still paid
- By kind: full while the last pass found a finding about behaviour, scoped when it found only text: Needs the kind of each finding, which no record holds today
- Two readers: two readers on the first pass, and how much they agree decides: Two readers of one model share blind spots

---

### How does the flow measure coverage?

> By claims, and changed lines as a lead: verify reads the changed lines that no test ran; no threshold

**Why:** recommendation: A changed line that no test runs points at a missing scenario or at unasked code, and verify knows both kinds of finding already.

**Not chosen:**

- By claims only: every scenario has a test, and every test names a scenario: A changed line that no test runs goes unseen
- By a percentage: the build fails under a number that the repo sets: A percentage says nothing about which behaviour is untested

---

### Should verify also plant small bugs by machine, to find cases that no test covers?

> Yes, at verify, as leads: once per change, where the repo names a tool for it

**Why:** recommendation: 9 of the 15 unnoticed bugs in the trial were a missing case, and a check that starts from an existing test cannot find a missing one.

**Not chosen:**

- No: A missing case that no test starts from stays unseen
- Yes, in every slice of the build: That cost in each slice

---

### What tells the docs writer where the docs need work?

> The four lists, and two checks by machine at verify: verify fails when a retired name still stands in a living doc, and when a link points to a removed doc

**Why:** recommendation: Seven verify passes came from a task with no end. A list has an end. The two checks cost nothing to run, and this repo's own check already fails on a broken link.

**Not chosen:**

- Nothing: it reads the whole diff and judges, as today: A task with no end
- Four lists in the plan: New, Changed, Retired and Removed; a tool finds the places, and the writer's report answers each one: Nothing checks the list after the build

---

### Who corrects a docs finding in the fix round?

> A docs writer: a fresh one, with the lists of the plan

**Why:** recommendation: In build-apply-lessons one sentence that a code writer wrote in a fix round was false, and it cost one more verify pass.

**Not chosen:**

- The code writer, as today: A code writer's sentence was false once and cost a verify pass

---

### What happens to something a verify reader finds outside the change?

> An entry in the debt log, and the report lists it under its own heading; it starts no fix round and does not stop verify from passing

**Why:** By outside i meant it may find something that was not part of this change but it is still a finding worth noting down

**Not chosen:**

- Only an entry in the debt log: the report of the pass does not mention it: You learn of it only when you open the log
- A finding of the change: the fix round fixes it before verify passes: A change grows with work nobody planned, and verify may never pass on an old repo

---

### How far outside the change may a verify reader look?

> What it reads anyway: each reader reports what it meets in its own reading, and the smell reader reads each file the diff touches in full

**Why:** recommendation: Debt next to the change is where the next change will work, and the reader has the file open anyway. My judgement, not researched.

**Not chosen:**

- Nowhere: a reader reports only what lies in the changed lines: Your wish to catch debt nearby is not met
- A sweep: as b, and once per change a reader goes through the whole repo: A sweep of the whole repo in every change is slow, and repeats what the last change found

---

### Which lists of code smells and anti-patterns does the new smell check use?

> Fowler's whole list, test smells and security weaknesses

**Why:** recommendation: The research on code smells found these the lists a reader judges best from a diff and the files it touches; a study of LLM reviewers found precision falls on complex smells.

**Not chosen:**

- Fowler's whole list only: the 12 of today and the rest of the book's list, such as Long Function, Global Data and Loops: Weak tests and unsafe input go unseen
- As b, and the design smells of whole classes and modules, such as a broken class hierarchy: The research says design smells of modules, such as cycles, need the whole program, so a diff reader guesses

---

### What does a smell in the change itself do?

> A lead, except a security weakness, which is a finding that the fix round fixes

**Why:** recommendation: A smell is a judgement call, and verify should not loop on taste, but a security weakness has a published entry to cite, and its cost is high. My judgement, not researched.

**Not chosen:**

- A lead, as today: listed and logged, never fixed by verify: An unsafe command can pass verify
- A finding: the fix round fixes every smell: Every judgement call of a reader becomes a fix round, and verify loops on taste

---

### Which leads of the change go into the debt log?

> Every lead, when verify finds it; its entry closes when a fix lands or you drop it

**Why:** recommendation: The log is only useful when nothing is lost on the way. My judgement, not researched.

**Not chosen:**

- None: the log holds only what lies outside the change: Leads of the change are lost as today
- Only the leads that you send there at the result gate: A lead waits for the gate, and the gate does not open on every change

---

### Where does the debt log live?

> It exists in the <home>/<project>/tech-debt.yaml

**Why:** It is supposed to persist outside of the runs in raw form. Some debt may take the form as github issues but the raw form will ALWAYS be in this file. The log should keep track of the status. It should not be complex with followups or anything like that. I also don't want to include it in the repo or as issues unless the I the user says so. We can create a new SKILL that the user can invoke outside of the main idea-to-code workflow that analyses the tech-debt and tidies it. And the same skill can be used to sort and pickup debt because the user wants work on it.

**Not chosen:**

- A file in the repo that a key of i2c.yaml names, written by a tool and carried by the change's commits: A change's pull request also carries entries about code it did not touch
- A file in your home folder for each project, outside the repo: Lives on one machine, and a fresh clone has no log
- Cards on the Plannotator Board: No file a tool can read, and a repo with Plannotator off has none

---

### Does each finding record say why it is a finding?

> Always: one sentence on how this place breaks what it cites

**Why:** recommendation: A reader that found the finding knows the why at that moment, and it costs one sentence; I advised only for your findings in the review, and I now think always is better. My judgement, not researched.

**Not chosen:**

- Only for a finding that goes to you: The writers of the fix round must find the point themselves
- Never: what it cites is the why: A later look at the records must open the code again

---

### On which passes do the two lead tools run: coverage of changed lines and planted bugs?

> Both once per change, on the first pass, over the whole diff

**Why:** Both give leads, which never stop verify; the owner set once per change for the costly one, and the same rule for both is one rule to hold.

**Not chosen:**

- Planted bugs once; coverage on every pass, over the scope of the pass: One more run of the whole suite on every pass, for leads that never block
- Both on every pass, over the scope of the pass: Breaks the owner's once per change for planted bugs, and costs the most

---

### What does the decisions check hold the code to?

> The owner's answers, and each choice of the agent that the code departs from with no entry in the ledger that replaces it

**Why:** The departure rule is only worth something when a silent departure is caught, and the reader has decisions.md open anyway.

**Not chosen:**

- The owner's answers only: A silent departure from a choice of the agent breaks the Build change's rule and nobody sees it

---

### Does this change run the examples of the docs, where a repo names a command for it?

> Yes, in this change: a mechanical check on every pass, where the repo names the command

**Why:** It is a verify check by the decision and by the plan of the four changes, and it needs only a command key.

**Not chosen:**

- No, it waits for the later docs change: A decided check of verify waits a whole change, and the plan of the four changes puts it here

---

### Is the debt skill part of this change?

> Its own small change, after the Ship change

**Why:** recommendation: Tidy and sort rules are best set on real entries, and the cost of verify grows with the size of a change. My judgement, not researched.

**Not chosen:**

- Yes, one more slice of this change: A larger change, and its tidy rules are designed before any real entry exists

---

### Does a finding that you keep after the third fix round go into the debt log?

> Yes: it gets a debt entry that names its finding record

**Why:** recommendation: You kept it knowing it is wrong, which is what debt is; the log is the place you said holds all of it. My judgement, not researched.

**Not chosen:**

- No: it stays only in findings.yaml: A defect you chose to ship is found only by reading old change folders

---

### Which folder holds the debt log?

> <home>/.i2c/debt/<project>/debt.yaml, a debt folder beside runs and research

**Why:** The owner's note of 2026-12-13: The tech-debt.yaml file should be named debt.yaml.

**Not chosen:**

- <home>/.i2c/<project>/debt.yaml, a project folder beside runs and research: Project folders and kind folders mix at one level

---

### How does the debt log keep the entries that are closed?

> A second file beside the log: closing an entry moves it to debt.archive.yaml in the same call; the log holds only open entries

**Why:** The owner's note of 2026-12-13: The tech-debt.yaml file should be named debt.yaml.

**Not chosen:**

- Closed entries stay in the log until an archive command moves those closed for more than 30 days into the archive file: A step that someone must run, or the log grows as in c
- No archive: closed entries stay in the log, and the tool's filter hides them: The raw file grows with closed entries, and the owner must filter to read it

---

### Which types of debt does the log know?

> Four types, one for each sort that verify finds: security, code, test and docs

**Why:** recommendation: The types follow where verify finds debt, so they cost no judgement; security stays its own type, as you asked. Research note 05 on the literature's types.

**Not chosen:**

- Two types: security and technical: Everything but security lands in one type, so sorting by type says little
- The types of the literature: design, defect, documentation, requirement, test, and security: Verify cannot see requirement or design debt from a diff, so some types stay empty and others are guesses

---

### How does an existing repo get the three new commands?

> Setup asks: one question for each of the three commands, with none as an answer, recommending a command the repo already shows; a migration from version 6 asks the same three

**Why:** recommendation: You asked for setup to handle it; a question per command does, and none keeps it cheap for a repo with no tool. A list of tools per language would age fast.

**Not chosen:**

- As in version 5: no question; the migration writes only the version, and the docs say how to add each key: A user learns of the commands only by reading the docs
- As b, and where the repo shows none, setup proposes the common tool of the repo's language with the line that installs it, which runs only on your yes: The kit keeps a list of tools per language that ages, and most tools still need a script that setup cannot write well

---

### Does the retired-name check read a main spec that a delta of the change modifies?

> No: such a spec is skipped, because the archive rewrites it from the delta

**Why:** The archive writes the delta into the spec, so a hit there is no stale text.

**Kept:** A main spec that a delta names is still skipped for the same reason; the test-file exception does not touch the specs.

**Not chosen:**

- Yes: every main spec is a living doc: Each change that retires a name would fail its own verify until the archive, which runs only after verify passes

---

### Does a lead in the report still hold the criterion open-finding of the result gate?

> Yes, as today: the owner sees the leads of the change at the gate

**Why:** No answer of the owner changed the criteria, apart from the new one on a changed decision.

**Not chosen:**

- No: only an Owner finding holds it, because the debt log keeps each lead: It changes when the gate stops, which no answer of the owner asked for

---

### Which files count as living docs for the two docs checks by machine, now that two test files name a retired name on purpose?

> Every tracked text file of the repo, except the records (the archive of changes, the ADR folder, the changelog, the change folder) and each file that matches repo.commands.test_files

**Why:** recommendation: A test of the detector must name the retired word, so skipping test files ends the false hit for good, and the test-file patterns already sit in i2c.yaml.

**Not chosen:**

- Every tracked text file of the repo, except the records, test files included, and each false hit is answered once per change: Every later change that retires a name and tests for it gets the same false findings

---

### What does each debt entry say about where it came from?

> The project and the thread of the run, its id and its name, beside the commit and the change

**Why:** I looked at the existing debt record and I noticed that the records does not contain thread ID, thread name, or project it originated from. Please add

**Not chosen:**

- As today: the time, the commit, the change, the pass, the check and the record: You must work out the thread from the change name

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| The debt tool writes the whole log or nothing | lost-data | The log lives outside every repo, so no history brings back an entry that a broken write loses. | agent |
| The debt log is one file per project | public-contract | The owner reads the file raw and the later debt skill reads it, so its form is a contract. | agent |
| The keys of verify | public-contract | Each repo that uses the kit writes these keys into its own i2c.yaml, and the check script refuses a wrong one. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| How many readers run the reading checks of a full pass? | One reader per check: a fresh reader for each reading check, side by side, and the session joins their reports | owner |
| Who starts the readers of verify? | The session: it starts one sub-agent for the mechanical checks and one reader per reading check, and joins their reports | owner |
| Where do the finding records live? | A file in the change folder, findings.yaml, archived with the change | owner |
| Which tool writes the finding records and the debt log? | Two small new tools: one for the records of verify, one for the debt log | owner |
| Where does the brief of the smell reader live? | In the code-review skill, as a second brief beside the standards brief; verify starts each as its own reader, and a review outside verify runs both | agent |
| Which kind of check are the two docs checks by machine and the examples of the docs? | Mechanical checks: they run in full on every pass, with an exit code, and a hit is a finding | agent |
| Who judges the output of the coverage and planted-bug tools? | One lead reader, on the first pass, that reads the output of both tools with the diff and judges each lead | agent |
| Where do the tests of the part The debt tool go? | its command line, with the home folder set to a temporary folder | agent |
| Where do the tests of the part The verify record tool go? | its command line, on a change folder in a temporary repo | agent |
| Where do the tests of the part The docs checks by machine go? | the command line of the verify record tool, on a temporary repo with a change folder | agent |
| Where do the tests of the part The runner go? | its command line, as today, with commands written into a temporary i2c.yaml | agent |
| Where do the tests of the part The config check and the migration go? | their command lines, on fixture folders | agent |
| Where do the tests of the part The judgement of the readers go? | Not proven by a test | agent |
| Which checks run in the mechanical stage, and which get a reader? | Mechanical, run by one fresh sub-agent: the test command, the check command, the slice check, the test lock, the examples of the docs, the two docs checks by machine, the Scenario and Fails when lines, the libraries, the answered past commits. A reader each: the code review, the smell check, unasked work, the docs, the ADRs, the decisions, the repo's own verify rules, OpenSpec's comparison, and on the first pass the leads | agent |
| Where do the tests of the part The skill texts go? | Not proven by a test: verify's reader checks each rule of the skill texts against its spec | rule |

### How many readers run the reading checks of a full pass?

> One reader per check: a fresh reader for each reading check, side by side, and the session joins their reports

**Why:** recommendation: Each reader has one question and less text to hold. Fewer repeat passes are expected, with no measurement.

**Not chosen:**

- One reader, as today: one fresh sub-agent runs every check and writes one report: One reader with six questions and a large text

---

### Who starts the readers of verify?

> The session: it starts one sub-agent for the mechanical checks and one reader per reading check, and joins their reports

**Why:** recommendation: It keeps your answer of one reader per check with no reliance on nesting, and the text is the same at step and run. Check note 04.

**Not chosen:**

- One verify sub-agent, which starts the readers itself: Rests on a sub-agent starting sub-agents, unchecked in agy, and lost replies when it does not wait
- One verify sub-agent, which runs every check itself, one after the other: Not one fresh reader per check, against your answer

---

### Where do the finding records live?

> A file in the change folder, findings.yaml, archived with the change

**Why:** But are they also supposed to be recorded in the tech-debt.yaml?

**Not chosen:**

- The run folder, outside the repo: Lives on one machine, and the archive of the change holds no record of verify
- Entries in the change's ledger, beside the decisions: The ledger prints decisions.md, and findings would mix with decisions there

---

### Which tool writes the finding records and the debt log?

> Two small new tools: one for the records of verify, one for the debt log

**Why:** recommendation: The debt log lives outside every change and the ledger lives inside one; one job per tool keeps each small. My judgement, not researched.

**Not chosen:**

- New commands of the ledger tool: A larger ledger tool, and the later debt skill depends on the ledger tool

---

### Where does the brief of the smell reader live?

> In the code-review skill, as a second brief beside the standards brief; verify starts each as its own reader, and a review outside verify runs both

**Why:** The code review already owns the smell baseline and runs outside verify; two briefs keep one reader per check in verify and a whole review outside it.

**Not chosen:**

- A new skill of its own for smells: A review outside verify would lose its smells unless it loads a second skill
- One brief in the code review that holds the standards and all three lists: One reader with the standards and three lists, against one reader per check

---

### Which kind of check are the two docs checks by machine and the examples of the docs?

> Mechanical checks: they run in full on every pass, with an exit code, and a hit is a finding

**Why:** A search for a name or a link gives a yes or a no, which is what a mechanical check is, and it runs in full on every pass by the owner's rule.

**Not chosen:**

- Parts of the docs reader's brief: A reader may miss a hit that a search never misses, and on a scoped pass it reads only the new commits

---

### Who judges the output of the coverage and planted-bug tools?

> One lead reader, on the first pass, that reads the output of both tools with the diff and judges each lead

**Why:** Both outputs ask one question of the same diff, and a reader can read any tool's form, so no parser is needed.

**Not chosen:**

- One reader for each tool: Two readers for one kind of judgement: is this untested line or unnoticed bug a missing case?
- The kit parses each tool's output into leads, with no reader: Each tool prints its own form, so the kit would need a parser per tool and still could not judge noise

---

### Where do the tests of the part The debt tool go?

> its command line, with the home folder set to a temporary folder

**Why:** A part of this kind has one seam in this repo: its command line, with the home folder set to a temporary folder.

---

### Where do the tests of the part The verify record tool go?

> its command line, on a change folder in a temporary repo

**Why:** A part of this kind has one seam in this repo: its command line, on a change folder in a temporary repo.

---

### Where do the tests of the part The docs checks by machine go?

> the command line of the verify record tool, on a temporary repo with a change folder

**Why:** A part of this kind has one seam in this repo: the command line of the verify record tool, on a temporary repo with a change folder.

---

### Where do the tests of the part The runner go?

> its command line, as today, with commands written into a temporary i2c.yaml

**Why:** A part of this kind has one seam in this repo: its command line, as today, with commands written into a temporary i2c.yaml.

---

### Where do the tests of the part The config check and the migration go?

> their command lines, on fixture folders

**Why:** A part of this kind has one seam in this repo: their command lines, on fixture folders.

---

### Where do the tests of the part The judgement of the readers go?

> Not proven by a test

**Why:** An agent's reading cannot run in a unit test; what it is told is proven as text by the row The skill texts of verify.

---

### Which checks run in the mechanical stage, and which get a reader?

> Mechanical, run by one fresh sub-agent: the test command, the check command, the slice check, the test lock, the examples of the docs, the two docs checks by machine, the Scenario and Fails when lines, the libraries, the answered past commits. A reader each: the code review, the smell check, unasked work, the docs, the ADRs, the decisions, the repo's own verify rules, OpenSpec's comparison, and on the first pass the leads

**Why:** A check with a yes or no answer needs no judgement, so it runs in full on every pass at little cost, like a command.

**Not chosen:**

- Only the commands are mechanical; every check that reads a file gets a reader: A check with a yes or no answer would read only the new commits on a scoped pass, and miss a test or a library that an earlier commit added

---

### Where do the tests of the part The skill texts go?

> Not proven by a test: verify's reader checks each rule of the skill texts against its spec

**Why:** The requirement The suite holds no word test bans a test that searches the prose of a Markdown file, and names such a test as a fault of the change that added it.

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Where do the two new tools live? | Both in skills/slice-build/, beside runner.py: findings.py and debt.py | agent |
| Where do the briefs of the readers stand? | A new file skills/slice-build/READERS.md, one section per reader; the code review's two briefs stay in skills/code-review/SKILL.md | agent |
| What does findings.yaml hold? | A list passes (number, full or scoped, from and to commits, time) and a list findings (id, pass, check, kind, cites, why, where, introduced_by, route, outcome, debt entry) | agent |
| What does the count rule count? | The findings of the change in the last full pass; leads and items outside the change do not count | agent |
| In which order do the writers of a fix round work when it has docs findings? | Test writer, code writer, then docs writer; commits: tests, fix, docs, report | agent |
| What is the name of the new criterion of the result gate? | changed-decision | agent |
| What is a text file for the docs checks by machine? | A file that git tracks, that reads as UTF-8 and that holds no NUL byte | agent |
| Which project does the debt tool write the log of? | The project of the repo, found as RUN.md finds it, so every worktree of the repo writes one log; in a workspace, the repo of the work | agent |
| Which names do the four new keys of i2c.yaml take? | repo.commands.coverage, repo.commands.planted_bugs, repo.commands.doc_examples and repo.verify.full_pass_at | owner |
| How does the coverage or planted-bug command get the base commit? | The runner adds the base as the last word of the command | owner |
| Does this form of a debt entry fit? | This form, with the commit at which the entry was found under found: { at, commit, change, pass, check, finding } | owner |
| What size does each new sub-agent of verify have? | Each reader large, as the code review and the verify sub-agent are today; the mechanical sub-agent medium | agent |
| Which names do the stages of verify take? | Intake, Mechanical checks, Reading checks, Report and verdict, Fix round, Result gate and hand-off | agent |
| Who writes the finding records of a pass? | Each sub-agent writes its own findings with findings.py add, and the tool holds a lock on the file; the session prints the report of the pass with findings.py report and shows it word for word | agent |
| Which commands and states does debt.py offer? | add, list (by type or by change), close (as fixed or dropped, with one sentence why) and path; ids D1, D2 and on, never used twice in a project; states open, fixed and dropped | agent |
| Which commands does findings.py offer? | pass (starts a pass and decides full or scoped by the count rule), add (one record; a lead or an item outside the change also gets a debt entry), done (marks a check as run, with an optional note), set (the route or the outcome of a record), report (the report of a pass in Markdown) and docs (the two docs checks by machine) | agent |
| Main replaced the requirement Phase documents tell their stages with Each phase document holds its stages, which verify's reader checks: which requirement does the workflow-docs delta modify? | Each phase document holds its stages, with main's text and only the stages of verify renamed | agent |
| The verify rules template still lists the code review and the check for unasked work, which verify now runs with readers of their own: do we take the two rules out of the template? | Take them out: the template and this repo's rules file lose the two checks, and the version 7 section of the migration guide tells the session to remove them from a repo's file where they stand as the template wrote them | owner |
| Where does the project of a debt entry come from? | The debt tool takes the folder name of the main checkout, the word the Inbox uses for the project | agent |
| How does the thread of the run reach a debt entry? | The session passes the thread id and the thread name to the record tool and the debt tool as two options; the record tool passes them on and writes them into no file of the repo | agent |
| How does the record tool take a change that the owner asks for at the result gate? | A record of the kind finding on the last pass, with the check result_gate, which cites the owner's comment, counted like any finding, for a change to code or tests only; a change to a doc is made at once with no record | owner |

### Where do the two new tools live?

> Both in skills/slice-build/, beside runner.py: findings.py and debt.py

**Why:** slice-build is the reference of build and verify and already holds the runner that verify calls; the debt skill change can move debt.py into its own folder.

**Not chosen:**

- findings.py in skills/verify/, debt.py in a new skills/debt/ folder: Two rules of the tree check change, and a skill folder with no skill
- Both in skills/ledger/, beside ledger.py: The ledger skill writes the records of a run, and the debt log is of no run

---

### Where do the briefs of the readers stand?

> A new file skills/slice-build/READERS.md, one section per reader; the code review's two briefs stay in skills/code-review/SKILL.md

**Why:** It mirrors BRIEFS.md for the writers, and keeps the verify skill to its stages.

**Not chosen:**

- In skills/verify/SKILL.md: The folder of a step command holds only SKILL.md, and the verify skill would pass its size limit

---

### What does findings.yaml hold?

> A list passes (number, full or scoped, from and to commits, time) and a list findings (id, pass, check, kind, cites, why, where, introduced_by, route, outcome, debt entry)

**Why:** The count rule and the scope of the next pass both need the record of each pass, also of a clean one.

**Not chosen:**

- Only the findings, with the pass number on each: A scoped pass needs the to commit of the last pass, and a pass with no finding would leave no trace

---

### What does the count rule count?

> The findings of the change in the last full pass; leads and items outside the change do not count

**Why:** The rule asks whether much was left to fix, and only a finding of the change is a thing to fix.

**Not chosen:**

- Everything the last full pass listed: A pass with many leads would force full passes that no finding asked for

---

### In which order do the writers of a fix round work when it has docs findings?

> Test writer, code writer, then docs writer; commits: tests, fix, docs, report

**Why:** As in the build, the docs follow the code they describe.

**Not chosen:**

- Docs writer first, then the test and code writers: The docs writer would describe code that the code writer then changes

---

### What is the name of the new criterion of the result gate?

> changed-decision

**Why:** It names what holds, as fix-round and open-finding do.

**Not chosen:**

- decision: Says nothing of the change, and every gate is about decisions

---

### What is a text file for the docs checks by machine?

> A file that git tracks, that reads as UTF-8 and that holds no NUL byte

**Why:** The content says whether a file is text; an extension list ages.

**Kept:** A text file is still a tracked file that reads as UTF-8 and holds no NUL byte; the test-file exception only leaves more files out.

**Not chosen:**

- A file with a known text extension: .md, .txt, .yaml, .html: A list of extensions misses a doc in a form it does not name, such as .rst or .adoc

---

### Which project does the debt tool write the log of?

> The project of the repo, found as RUN.md finds it, so every worktree of the repo writes one log; in a workspace, the repo of the work

**Why:** Debt belongs to the repo, not to a worktree; the kit already has the rule that finds the repo's project.

**Not chosen:**

- The folder that the session started in: Each worktree would get a log of its own, and the debt of one repo would scatter

---

### Which names do the four new keys of i2c.yaml take?

> repo.commands.coverage, repo.commands.planted_bugs, repo.commands.doc_examples and repo.verify.full_pass_at

**Why:** recommendation: One word for one thing across the docs, the skill and the config. My judgement, not researched.

**Not chosen:**

- repo.commands.coverage, repo.commands.mutation, repo.commands.doc_tests and repo.verify.full_pass_after: The docs say planted bugs, and the key would say another word

---

### How does the coverage or planted-bug command get the base commit?

> The runner adds the base as the last word of the command

**Why:** recommendation: It reuses what the runner does today, and research note 03 found that most tools take the base as the value of their last option.

**Not chosen:**

- The command holds the word {base}, and the runner puts the base in its place: A new rule in the runner, which must quote what it puts into the command

---

### Does this form of a debt entry fit?

> This form, with the commit at which the entry was found under found: { at, commit, change, pass, check, finding }

**Why:** The owner's note: It should include git commit as well. Because otherwise it would be hard to find the exact same lines again.

**Not chosen:**

- This form, and a size: the cost to fix, small, medium or large: A reader guesses the size, and the owner asked for a log that is not complex
- A lighter form: id, type, state, text and where only: No why, and no way back to the finding and the change that found it

---

### What size does each new sub-agent of verify have?

> Each reader large, as the code review and the verify sub-agent are today; the mechanical sub-agent medium

**Why:** The sizes follow the roles of MODELS.md: judging is large, running and comparing is medium.

**Not chosen:**

- Every new sub-agent large: The mechanical sub-agent runs commands and compares lines, which needs no large model
- Every reader medium: The readers judge, as the code review does, and judgement is the role of the large size

---

### Which names do the stages of verify take?

> Intake, Mechanical checks, Reading checks, Report and verdict, Fix round, Result gate and hand-off

**Why:** The two names say the two kinds of check that the owner decided: mechanical in full, reading by one reader each.

**Not chosen:**

- Intake, Checks, Readers, Report and verdict, Fix round, Result gate and hand-off: Checks says nothing of which kind, and Readers names the agents, not the work

---

### Who writes the finding records of a pass?

> Each sub-agent writes its own findings with findings.py add, and the tool holds a lock on the file; the session prints the report of the pass with findings.py report and shows it word for word

**Why:** The report then comes from the records alone, so the session changes no word of it, as today.

**Not chosen:**

- Each sub-agent replies with its findings, and the session records them: The session that built would retype each finding, and could change a word of it

---

### Which commands and states does debt.py offer?

> add, list (by type or by change), close (as fixed or dropped, with one sentence why) and path; ids D1, D2 and on, never used twice in a project; states open, fixed and dropped

**Why:** Four commands cover write, read and close; the tidy and the sort wait for the debt skill.

**Not chosen:**

- add and close only: The owner would read the YAML by hand to see what is open of one type

---

### Which commands does findings.py offer?

> pass (starts a pass and decides full or scoped by the count rule), add (one record; a lead or an item outside the change also gets a debt entry), done (marks a check as run, with an optional note), set (the route or the outcome of a record), report (the report of a pass in Markdown) and docs (the two docs checks by machine)

**Why:** A rule in a tool gets a test; a rule in a text gets only a text test.

**Not chosen:**

- add and report only; the session decides full or scoped and writes the debt entries itself

---

### Main replaced the requirement Phase documents tell their stages with Each phase document holds its stages, which verify's reader checks: which requirement does the workflow-docs delta modify?

> Each phase document holds its stages, with main's text and only the stages of verify renamed

**Why:** The delta must modify a requirement that main holds, or the archive refuses it; the new stage names are the one change.

**Not chosen:**

- Phase documents tell their stages, added again with its checks by check_tree.py: Two requirements would name the stages of verify.md, and the tree check no longer checks the words of a phase document

---

### The verify rules template still lists the code review and the check for unasked work, which verify now runs with readers of their own: do we take the two rules out of the template?

> Take them out: the template and this repo's rules file lose the two checks, and the version 7 section of the migration guide tells the session to remove them from a repo's file where they stand as the template wrote them

**Why:** recommendation: The template is the first thing a new repo reads about its verify rules, and two dead rules in it mislead; version 7 is being written in this change, so the step costs little now.

**Not chosen:**

- Keep them: the template stays as it is, and the reader of the rules file keeps skipping the two checks wherever a file names them: Each repo keeps two rules that never run through the file, and the plugin's own template disagrees with its verify skill

---

### Where does the project of a debt entry come from?

> The debt tool takes the folder name of the main checkout, the word the Inbox uses for the project

**Why:** The tool finds the main checkout already, so no caller can leave the project out, and the Inbox shows the same word.

**Not chosen:**

- The debt tool takes the path of the main checkout: It says what the folder of the log says already, and it is a local path
- The name of the repo on its git host, owner and repo: A repo with no remote has none

---

### How does the thread of the run reach a debt entry?

> The session passes the thread id and the thread name to the record tool and the debt tool as two options; the record tool passes them on and writes them into no file of the repo

**Why:** Two options are the smallest change, and findings.yaml is committed, where the commit rules allow no conversation id.

**Not chosen:**

- The record tool reads the thread from run.yaml in the run folder: run.yaml holds no thread today, so it needs a new field and a new ledger command

---

### How does the record tool take a change that the owner asks for at the result gate?

> A record of the kind finding on the last pass, with the check result_gate, which cites the owner's comment, counted like any finding, for a change to code or tests only; a change to a doc is made at once with no record

**Why:** Fix it: only a change to code or tests becomes a record, as the owner gate says; the spec, the skill and the docs say the same, and the command drops the two thread options

**Not chosen:**

- The same record for every change that the owner asks for, and the docs route takes the record of a doc change: A new case for the docs route, which today takes only the checks docs, retired_name and removed_link

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| What do the four lists of the Docs section hold? | New: the stages, readers and passes of verify, the finding records and the debt log in docs/reference/verify.md; the four keys in docs/reference/setup.md; the terms reader, lead, finding record, debt log, full pass and scoped pass in GLOSSARY.md. Changed: the fix round (search one fix round, once more, second pass, single round), the stages of verify (search Repo checks, Stage 3: Review), the smell baseline of the code review (search smell baseline, Fowler), the criteria of the result gate (search open-finding), the docs check (search docs check), and the two stage maps diagrams/verify-stages.svg and diagrams/fix-round.svg. Retired: Repo checks. Removed: none | agent |
| With no stage table in the tree check, who renames the stages of verify in docs/reference/verify.md, docs/reference/README.md, workflow.html and diagrams/verify-stages.svg? | The docs pass, from the Docs section, as for the other docs of the change | agent |
| Which open slices become slices of text only, now that the row The skill texts is not proven by a test? | S7, S8, S9 and S11, whose Seam lines name only The skill texts; S5 and S10 change code too, keep their tests of code and lose their text tests | rule |
| S1, a closed slice, added three word tests of skills/verify/SKILL.md: how do they leave the suite? | S7 deletes them, as it rewrites the verify skill, and S1 keeps its block and its tasks | agent |
| S5 and S10 change code and skill text, and the test writer of a slice built tests first maps each scenario that it delivers to a test: where do their scenarios of skill text go? | Two new slices of text only: S12, setup's three questions and their lines in the guide's section of version 7, after S5; S13, up to three fix rounds with a docs writer, after S7 and S10 | agent |
| How is the change cut into slices? | Fourteen slices, as built: S1 a pass records a failed test run, logged at a stage of verify, and a lead that lands in the debt log; S2 the debt log in full; S3 the finding records and the count rule; S4 the docs checks by machine; S5 the four keys and config version 7; S6 the runner runs the three commands with the base for two; S7 the stages, the mechanical sub-agent and the readers of verify; S8 the smell reader; S9 the lead tools and the examples of the docs; S10 the route and the outcome of a record; S11 the decisions reader and the criterion changed-decision; S12 setup's three questions, in text only; S13 up to three fix rounds with a docs writer, in text only; S14 the template of the verify rules holds only the rules of a repo, in text only | agent |

### What do the four lists of the Docs section hold?

> New: the stages, readers and passes of verify, the finding records and the debt log in docs/reference/verify.md; the four keys in docs/reference/setup.md; the terms reader, lead, finding record, debt log, full pass and scoped pass in GLOSSARY.md. Changed: the fix round (search one fix round, once more, second pass, single round), the stages of verify (search Repo checks, Stage 3: Review), the smell baseline of the code review (search smell baseline, Fowler), the criteria of the result gate (search open-finding), the docs check (search docs check), and the two stage maps diagrams/verify-stages.svg and diagrams/fix-round.svg. Retired: Repo checks. Removed: none

**Why:** Each list item names the doc or the words to search, so the docs writer has an end, and the retired-name check has a name to look for.

**Not chosen:**

- No lists: the docs writer reads the whole diff and judges: The owner decided the four lists, because a task with no end gave seven verify passes

---

### With no stage table in the tree check, who renames the stages of verify in docs/reference/verify.md, docs/reference/README.md, workflow.html and diagrams/verify-stages.svg?

> The docs pass, from the Docs section, as for the other docs of the change

**Why:** The Docs section already lists the stages of verify under Changed, with the searches Repo checks and Stage 3: Review and the stage map; nothing forces the docs to move with the skill in S7.

**Not chosen:**

- S7, as task 7.4 planned: Task 7.4 wrote them in S7 only so that the stage table of the tree check matched; with no table, S7 would write docs before the docs pass and outside its lists

---

### Which open slices become slices of text only, now that the row The skill texts is not proven by a test?

> S7, S8, S9 and S11, whose Seam lines name only The skill texts; S5 and S10 change code too, keep their tests of code and lose their text tests

**Why:** A slice whose every Seam row says Not proven by a test is a slice of text only; a slice that names a row that a test proves is built tests first.

---

### S1, a closed slice, added three word tests of skills/verify/SKILL.md: how do they leave the suite?

> S7 deletes them, as it rewrites the verify skill, and S1 keeps its block and its tasks

**Why:** The three tests pin the words of the text that S7 rewrites, so the slice that rewrites the text deletes them in the same commit; the Text-Only trailer lets that commit delete test lines under the test lock, and no word test is red at any slice.

**Not chosen:**

- A fix slice S12 of text only deletes them, and S1 keeps its block and its tasks: The build runs the slices in their order, so S12 would come after S7, whose rewrite of the verify skill can turn the three tests red before the whole suite of S10
- They stay, and verify's reader names them: A fault that the plan knows of would stand until verify, and the fix round would delete them anyway

---

### S5 and S10 change code and skill text, and the test writer of a slice built tests first maps each scenario that it delivers to a test: where do their scenarios of skill text go?

> Two new slices of text only: S12, setup's three questions and their lines in the guide's section of version 7, after S5; S13, up to three fix rounds with a docs writer, after S7 and S10

**Why:** S5 keeps the keys, the step to version 7 and the heading of its section in the guide, which the tree check ties to the version; S10 keeps findings.py set; the rest is skill text that verify's reader checks.

**Not chosen:**

- They stay in S5 and S10, and the test writer lists them as not proven: The red check fails a slice whose report leaves a delivered scenario without a test, and a word test is banned

---

### How is the change cut into slices?

> Fourteen slices, as built: S1 a pass records a failed test run, logged at a stage of verify, and a lead that lands in the debt log; S2 the debt log in full; S3 the finding records and the count rule; S4 the docs checks by machine; S5 the four keys and config version 7; S6 the runner runs the three commands with the base for two; S7 the stages, the mechanical sub-agent and the readers of verify; S8 the smell reader; S9 the lead tools and the examples of the docs; S10 the route and the outcome of a record; S11 the decisions reader and the criterion changed-decision; S12 setup's three questions, in text only; S13 up to three fix rounds with a docs writer, in text only; S14 the template of the verify rules holds only the rules of a repo, in text only

**Why:** The cut follows the slices the build delivered: a choice of the build moved the skill text of S5 and S10 into S12 and S13, and the owner's answer on the template of the verify rules added S14.

**Not chosen:**

- Eleven slices, as planned: setup's three questions in S5 and the fix rounds in S10: The build moved setup's three questions out of S5 and the fix rounds out of S10 into two slices of text only, and the owner's answer on the verify rules template added S14, so the eleven slices no longer describe the change
