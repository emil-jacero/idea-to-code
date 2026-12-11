# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### What does a critical mark stand on?

> On a requirement of the change: the mark names the requirement, one criterion and one sentence why

**Doubt:** A requirement with one risky case among many gets the extra care on every test of it, which may cost the build time for little gain.

### By which written criteria is a behaviour critical?

> By one of four criteria, each one sentence, and by no other reason. Money: it moves, charges, refunds or computes an amount of money. Lost data: a fault in it destroys or corrupts stored data, or loses a write. Security: it decides who may see or do something, handles a secret, or passes input from outside to a command, a query or a file path. A public contract: code or people outside the repo rely on its form, such as a public API, a command with its options and exit codes, a file format or a config key

**Doubt:** A project whose worst faults are none of the four, such as a destructive command in an operations repo, gets no mark until the Build change brings a project's own criteria.

### When does the agent offer to keep an answer as a rule?

> Once, after an answer of the owner on a point of a topic of Program design that a later change could meet again. An answer that fits only this change gets no offer. In a round of the Inbox the offer goes in the next message

**Doubt:** The agent may judge too many answers as fit for one change only, and then the same question comes back in the next change.

### Which size does the reader of a library check have?

> Medium

**Doubt:** A medium reader can still give a wrong all-clear on a look-alike name, and nothing checks the reader.

### What does the Seam line of a slice hold?

> The name of each row of the seam map that the tests of the slice go through, word for word: one row in most slices, and two or more names with a semicolon between them where the tests of a slice go through more than one interface. A change folder from before, with no seam map, keeps its Seam line as an interface in words, and the build reads it as today

**Doubt:** A repo whose slice check script reads the Seam line as an interface in words may fail on the name of a row, and a slice that names two rows may hide a cut that should have been two slices.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| Where does the test strategy of a project live? | In the repo and in the change: the repo holds the lasting part, and a change decides only what is its own | owner |
| Who marks a behaviour of a change as critical? | The agent, by written criteria: money, lost data, security, a public contract; the decisions file prints the marks under Product design, and the owner corrects them at the plan gate | owner |
| At which level of the design is the seam of a part decided? | At Architecture design, as a seam map: one table with a row per part, which says where its tests go, what they catch and miss, and what stands in for each outside system | owner |
| Which rows of the seam map are a question to the owner? | Only a row with a real alternative: the other rows are the agent's choices, printed in the decisions file | owner |
| What happens when no row of the seam map catches a critical behaviour, or an answer of the owner? | The agent closes the gap, with a new seam or a new scenario, or writes that the behaviour is not proven by a test, which the owner sees at the plan gate | owner |
| What does the level Program design write down for the interfaces? | An interface sheet: one block per row of the seam map, with the exact names, what a caller must know and what it hides, and nothing of the inside | owner |
| Is the interface sheet checked against the scenarios? | Before the plan gate, by the agent: every scenario of a part can be checked through its sheet, and every error and result on the sheet has a scenario | owner |
| In which order does the flow prefer a library, when no rule of the repo says otherwise? | What is there first: what the language gives, then what the repo already has, then the best new library that passes the checks, and own code where the need is small | owner |
| Who may add a library to a change? | The plan names every library: the Idea phase settles each one, and the build adds none | owner |
| How does an answer of the owner become a rule of the repo? | The agent offers it once after the answer: for this change, or as a rule of the repo; a rule goes into a file that rules.written_standards lists, so later answers are by rule and the code review holds the code to it | owner |
| Does Program design get a list of topics, with a switch for each? | A list of topics, interfaces, libraries, errors, layout and names, each with a switch in i2c.yaml; the agent decides a topic that is off, silently | owner |
| How deep does the library check go? | By script, and an agent reads what no script can fetch: a look-alike name that is more popular, how the project handles security reports, whether a warning on the sheet is real | owner |
| What happens when a fact on the library sheet is bad? | A flag: the sheet marks each bad fact, the agent says for each whether it is real, and the owner judges; a name that the registry does not know is never proposed | owner |
| Which libraries get the library check? | A library that is new to the repo, with the script and the reader, and each version that the plan changes, with the script only | owner |
| What tells the docs writer where the docs need work? | The four lists, and two checks by machine at verify: a retired name still stands in a living doc, and a link points to a removed doc | owner |
| Where do the settings of this change go, while another change rewrites the config file? | This change leaves the config file alone: every topic is on, and the switches, the test strategy document and its first version by setup go into the Build change, which is planned after both are released | owner |
| Which package systems does the first library check cover? | All seven systems for the facts of deps.dev and of the vulnerability database, and the registry's own facts for PyPI and npm | owner |
| What does a critical mark stand on? | On a requirement of the change: the mark names the requirement, one criterion and one sentence why | agent |
| By which written criteria is a behaviour critical? | By one of four criteria, each one sentence, and by no other reason. Money: it moves, charges, refunds or computes an amount of money. Lost data: a fault in it destroys or corrupts stored data, or loses a write. Security: it decides who may see or do something, handles a secret, or passes input from outside to a command, a query or a file path. A public contract: code or people outside the repo rely on its form, such as a public API, a command with its options and exit codes, a file format or a config key | agent |
| How does Program design work through its topics, while every topic is on? | Each topic has a fixed result in the plan. Interfaces: the interface sheet. Libraries: the Libraries section, which says none when the change adds none. Errors: the errors that a caller can get, on the sheet. Layout and names: the agent's choices on where the code stands and what it is called, in the ledger. A point of a topic is a question to the owner only when it has two real options and no written rule settles it | agent |
| Which changes get the four new sections of the design? | Every change that has a design. A small change with no design gets none of them and keeps its seam on the Seam line of each task section. A change that adds or changes a library is written with a design, also when it is small, so that its Libraries section exists | agent |
| What does the plan gate show of the critical marks and of what no test proves? | Right after the least-confident choices, the overview of the plan gate lists each critical behaviour with its criterion, and each behaviour that the plan says is not proven by a test | agent |
| What happens with a library that the public registry does not know, such as one of a private registry? | The agent never proposes it. When the owner names such a library, the plan lists it with the words that it was not checked, because the public registry does not know it | agent |
| When does the library check not run? | When side steps are off in the config file. The question on the library then goes to the owner with no sheet, and says that the check did not run | agent |
| When does the agent offer to keep an answer as a rule? | Once, after an answer of the owner on a point of a topic of Program design that a later change could meet again. An answer that fits only this change gets no offer. In a round of the Inbox the offer goes in the next message | agent |
| Does the library check read the registry of Go too, beside PyPI and npm? | Yes: PyPI, npm and Go get the facts of their own registry | owner |
| Which behaviours of this change itself are critical, by the criteria that it brings? | Eight behaviours. Security: the script of the library check sends the name of a library to outside services. A public contract: the command line of that script; its answer for a name that the registry does not know; the record of a critical mark in the ledger; a ledger from before keeps its printed decisions file; the Seam line of a slice; the four sections of a design. Lost data: a kept answer is written into a file of written standards that the repo already holds | agent |
| Does the library check run for a library that is private? | No. The session calls the script for no library that the owner names as private, and for none for which the config of the package manager in the repo names a registry of its own. The plan lists such a library as not checked | agent |

### Where does the test strategy of a project live?

> In the repo and in the change: the repo holds the lasting part, and a change decides only what is its own

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- In the change only: each change decides its own tests: Every change starts from nothing
- In the repo only: A change cannot say what is special about it

---

### Who marks a behaviour of a change as critical?

> The agent, by written criteria: money, lost data, security, a public contract; the decisions file prints the marks under Product design, and the owner corrects them at the plan gate

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- Nobody: every behaviour gets the same care: A wrong payment gets the care of a wrong label
- The owner, in a question for each change: One more stop in every change

---

### At which level of the design is the seam of a part decided?

> At Architecture design, as a seam map: one table with a row per part, which says where its tests go, what they catch and miss, and what stands in for each outside system

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- In Slices and tests, after Program design, as today: The design bends to the tests before anyone decided where the tests go
- At Program design, with the signatures: Too late to shape the parts

---

### Which rows of the seam map are a question to the owner?

> Only a row with a real alternative: the other rows are the agent's choices, printed in the decisions file

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- Every row: A stop for rows that have only one sensible seam
- No row: the whole map is the agent's choice: A contested seam gets no answer before the tests are locked

---

### What happens when no row of the seam map catches a critical behaviour, or an answer of the owner?

> The agent closes the gap, with a new seam or a new scenario, or writes that the behaviour is not proven by a test, which the owner sees at the plan gate

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- Nothing: the map is a picture, and no check reads it: A critical behaviour can have no proof, and nobody sees it
- The write stops until every such behaviour has a row that catches it: Some decisions cannot be shown by a test at a fair cost

---

### What does the level Program design write down for the interfaces?

> An interface sheet: one block per row of the seam map, with the exact names, what a caller must know and what it hides, and nothing of the inside

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- Nothing: the writers decide the names in the build: The tests and the code can disagree on a name
- A full outline of every signature of the change: It fixes the inside, which the code writer should own

---

### Is the interface sheet checked against the scenarios?

> Before the plan gate, by the agent: every scenario of a part can be checked through its sheet, and every error and result on the sheet has a scenario

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- No: the sheet and the scenarios stay apart: A scenario that no interface can show is found only in the build
- Before the plan gate and at verify: also, a test that reaches past the sheet is a finding: No evidence that such tests are a problem

---

### In which order does the flow prefer a library, when no rule of the repo says otherwise?

> What is there first: what the language gives, then what the repo already has, then the best new library that passes the checks, and own code where the need is small

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- Best fit first, then reuse: More dependencies to keep safe

---

### Who may add a library to a change?

> The plan names every library: the Idea phase settles each one, and the build adds none

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- A writer may propose one in the build, as today: The decision comes late, with no facts on the library

---

### How does an answer of the owner become a rule of the repo?

> The agent offers it once after the answer: for this change, or as a rule of the repo; a rule goes into a file that rules.written_standards lists, so later answers are by rule and the code review holds the code to it

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- It does not: each change asks again: The same question in every change
- Every answer becomes a rule: A choice of one change binds every later one

---

### Does Program design get a list of topics, with a switch for each?

> A list of topics, interfaces, libraries, errors, layout and names, each with a switch in i2c.yaml; the agent decides a topic that is off, silently

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- No list: the agent asks what it finds: A project cannot turn a kind of question off

---

### How deep does the library check go?

> By script, and an agent reads what no script can fetch: a look-alike name that is more popular, how the project handles security reports, whether a warning on the sheet is real

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- By script only: Some facts need a reader
- Both, and a trial install in an isolated place: Heavy, and a change adds a library rarely

---

### What happens when a fact on the library sheet is bad?

> A flag: the sheet marks each bad fact, the agent says for each whether it is real, and the owner judges; a name that the registry does not know is never proposed

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- Nothing: the sheet shows the facts, and the owner judges: A bad fact is easy to miss
- A stop: a library with a bad fact cannot be proposed: The sources say that a bad value is no proof of a risk

---

### Which libraries get the library check?

> A library that is new to the repo, with the script and the reader, and each version that the plan changes, with the script only

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- Only a library that is new to the repo: A changed version brings its own vulnerabilities
- Every library of the repo, in every change: It checks what the change does not touch

---

### What tells the docs writer where the docs need work?

> The four lists, and two checks by machine at verify: a retired name still stands in a living doc, and a link points to a removed doc

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- Nothing: it reads the whole diff and judges, as today: A task with no end
- Four lists in the plan: New, Changed, Retired and Removed; a tool finds the places, and the writer's report answers each one: The lists must be right

---

### Where do the settings of this change go, while another change rewrites the config file?

> This change leaves the config file alone: every topic is on, and the switches, the test strategy document and its first version by setup go into the Build change, which is planned after both are released

**Why:** recommendation: A switch only turns a topic off, and a topic asks only a point with two real options, so the wait costs little. The Build change adds settings of its own (the table of text files, the style guide, the test commands) and is planned on the new form anyway. Source: the ledger of the run config-form, and the plan of the four changes.

**Not chosen:**

- This change adds its keys in today's form, and the change that merges second is adapted: The second change needs a refine, because both rewrite the same requirements, the check script and setup: about one slice of rework
- The grill of this change goes on now, and the change is written when config-form is released: This change waits for config-form, and the Build, Verify and Ship changes wait behind it

---

### Which package systems does the first library check cover?

> All seven systems for the facts of deps.dev and of the vulnerability database, and the registry's own facts for PyPI and npm

**Why:** I use Go a lot as well

**Not chosen:**

- PyPI and npm only: A Go, Rust, Java, .NET or Ruby project gets no check
- All seven systems, each with the facts of its own registry: Five more registry forms to learn and to test before the first release

---

### What does a critical mark stand on?

> On a requirement of the change: the mark names the requirement, one criterion and one sentence why

**Why:** A requirement is the unit that states a behaviour in a spec, and its scenarios are its cases, so one mark covers every test of the behaviour.

**Not chosen:**

- On a single scenario: A behaviour would need a mark for each of its cases, and a new scenario of a critical requirement would go unmarked

---

### By which written criteria is a behaviour critical?

> By one of four criteria, each one sentence, and by no other reason. Money: it moves, charges, refunds or computes an amount of money. Lost data: a fault in it destroys or corrupts stored data, or loses a write. Security: it decides who may see or do something, handles a secret, or passes input from outside to a command, a query or a file path. A public contract: code or people outside the repo rely on its form, such as a public API, a command with its options and exit codes, a file format or a config key

**Why:** The owner named these four, and a closed list keeps the marks the same in every change. A project's own criteria come with the test strategy document, in the Build change.

**Not chosen:**

- By the four criteria, or by any other reason that the agent writes down: A mark by feel cannot be compared from change to change, and the list of marks grows

---

### How does Program design work through its topics, while every topic is on?

> Each topic has a fixed result in the plan. Interfaces: the interface sheet. Libraries: the Libraries section, which says none when the change adds none. Errors: the errors that a caller can get, on the sheet. Layout and names: the agent's choices on where the code stands and what it is called, in the ledger. A point of a topic is a question to the owner only when it has two real options and no written rule settles it

**Why:** A fixed result per topic makes a missing topic visible in the plan, and it keeps the rule of today on when a point is asked.

**Not chosen:**

- The topics are a reminder, and the agent asks what it finds: Nobody could tell from a plan whether a topic was worked through

---

### Which changes get the four new sections of the design?

> Every change that has a design. A small change with no design gets none of them and keeps its seam on the Seam line of each task section. A change that adds or changes a library is written with a design, also when it is small, so that its Libraries section exists

**Why:** The rule of the repo lets a small change go without a design, and the owner was told that a small change gains nothing from the map. The list of libraries must exist wherever a library enters.

**Not chosen:**

- Every change, also a small one: A change of one part would carry a map of one row and three empty sections

---

### What does the plan gate show of the critical marks and of what no test proves?

> Right after the least-confident choices, the overview of the plan gate lists each critical behaviour with its criterion, and each behaviour that the plan says is not proven by a test

**Why:** The owner decided to correct the marks at the plan gate and to see each unproven behaviour there, so both must stand in front of the owner.

**Not chosen:**

- Nothing more: the owner finds them in the decisions file and in the design: The owner corrects the marks at the plan gate, and would have to search two files first

---

### What happens with a library that the public registry does not know, such as one of a private registry?

> The agent never proposes it. When the owner names such a library, the plan lists it with the words that it was not checked, because the public registry does not know it

**Why:** Not found means only that the name is not in that registry, and a private registry gives the same answer, so only the owner can vouch for such a name.

**Not chosen:**

- The check is left out with no word: The plan would not show that a library entered unchecked

---

### When does the library check not run?

> When side steps are off in the config file. The question on the library then goes to the owner with no sheet, and says that the check did not run

**Why:** The library check is side work and calls three outside services. The switch for side steps exists already, so this needs no new key of the config file.

**Not chosen:**

- It always runs: A project that turned side work off would still have package names sent to outside services

---

### When does the agent offer to keep an answer as a rule?

> Once, after an answer of the owner on a point of a topic of Program design that a later change could meet again. An answer that fits only this change gets no offer. In a round of the Inbox the offer goes in the next message

**Why:** A rule is worth keeping only when the same point returns. The owner decided that the offer comes once.

**Not chosen:**

- After every answer of the owner at Program design: Most answers name a thing of one change, so most offers would be noise

---

### Does the library check read the registry of Go too, beside PyPI and npm?

> Yes: PyPI, npm and Go get the facts of their own registry

**Why:** recommendation: Your note says that Go matters to you, and the check of today shows that the proxy gives what the sheet needs. Source: the runnable check on the Go module proxy, kept with this run.

**Not chosen:**

- No: Go gets the facts of deps.dev and of the vulnerability database only, as Cargo, Maven, NuGet and RubyGems do: For Go the proof that a name exists rests on deps.dev alone, which can lag behind the proxy

---

### Which behaviours of this change itself are critical, by the criteria that it brings?

> Eight behaviours. Security: the script of the library check sends the name of a library to outside services. A public contract: the command line of that script; its answer for a name that the registry does not know; the record of a critical mark in the ledger; a ledger from before keeps its printed decisions file; the Seam line of a slice; the four sections of a design. Lost data: a kept answer is written into a file of written standards that the repo already holds

**Why:** Each of the eight meets one written criterion. The ledger tool of today has no command for a mark, so the marks of this change stand here as one choice, and the plan gate shows them after the least-confident choices.

**Not chosen:**

- None: the change is text and two tools of the kit, with no money and no stored data of a user: The plans, the ledgers and the Seam lines of every repo that installs the kit rely on these forms, and the script is the first part of the kit that calls an outside service

---

### Does the library check run for a library that is private?

> No. The session calls the script for no library that the owner names as private, and for none for which the config of the package manager in the repo names a registry of its own. The plan lists such a library as not checked

**Why:** The script sends the name of a library to public services. A name of a private library is a private detail of the project, and the answer would be not found in any case.

**Not chosen:**

- Yes: the script runs, and the public registry answers that it does not know the name: The name of an internal library would go to three public services, and a public name that someone registers later could take its place

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| What form does the lasting part of the test strategy take in a repo? | Both: the commands as keys in i2c.yaml, the rest as a document that i2c.yaml points to, and setup writes the first version | owner |
| Where do the four new parts of a plan stand in the change folder? | As four sections of `design.md`, before its Slices section: Seam map, Interface sheet, Libraries and Docs; the first line of each names its level | owner |
| Where does a kept answer go when the repo lists no file for its written standards? | `CODING_STANDARDS.md` at the root of the repo, which the code review reads by default | owner |
| Where does a critical mark live, so that the decisions file can print it? | As a record in the ledger, written by a command of the ledger tool and printed as a table under Product design of the decisions file | agent |
| How does the ledger hold the rows of the seam map? | Each row is an entry of the scope architecture: a question to the owner for a row with a real alternative, in the form that says what each option catches and misses, and a choice of the agent for every other row | agent |
| How is a behaviour that no row of the seam map catches recorded? | After the map is drawn, the agent holds each critical behaviour, and each answer of the owner that says what the code must do or hold, against the rows. Each gap gets an entry of its own: closed by a new row or a new scenario, or not proven by a test, with the reason | agent |
| Where does the library check live in the kit? | In a method skill of its own, library-check, with its script beside the skill text, as the ledger tool stands beside its skill | agent |
| Which size does the reader of a library check have? | Medium | agent |
| How does the Idea phase get the words for an interface? | It loads the codebase-design skill when Program design starts the topic of the interfaces, before it writes the sheet | agent |
| Does the write stage write the four sections in a repo whose own rule for the design does not name them? | Yes, in every repo. The example config of the kit and the config of this repo gain a rule line that names the four sections | agent |
| When do the two checks of the interface sheet run? | In the stage Checks and gate, after the specs are written and before the plan commit | agent |
| What form do the four lists for docs have? | A fixed form in the Docs section of the design: four headings, New, Changed, Retired and Removed, each with one item per line or the word none. A New item names what a reader must learn and the doc that will say it. A Changed item names the behaviour and the words to search for. A Retired item is a name. A Removed item is a doc or a section of one | agent |
| How does a kept answer reach the file of the written standards? | As a capture in the run folder, which the write stage writes into the file and the plan commit carries | rule |
| What does the Seam line of a slice hold? | The name of each row of the seam map that the tests of the slice go through, word for word: one row in most slices, and two or more names with a semicolon between them where the tests of a slice go through more than one interface. A change folder from before, with no seam map, keeps its Seam line as an interface in words, and the build reads it as today | agent |
| How does a test see what the script of the library check sends to a service? | A saved answer holds the address that was called and the text that was sent. A replay takes a saved answer only when both equal what the script would send, and counts it as no answer otherwise. What the script sends in a header is not proven by a test | agent |
| How does a test see that a plan holds the four sections and that each Seam line names a row? | The lint of the ledger tool checks both on a change folder: each name on a Seam line against the rows of the seam map, where the design holds one, and the four sections with their order, where the ledger is of the new form | agent |
| How does a test see that a kept answer is added to the file of written standards and that nothing of the file is lost? | It is not proven by a test. The session writes the file by the skill text, the plan commit holds the change of the file, and the owner reads it at the plan gate | agent |

### What form does the lasting part of the test strategy take in a repo?

> Both: the commands as keys in i2c.yaml, the rest as a document that i2c.yaml points to, and setup writes the first version

**Why:** recommendation: This was the recommendation in the review. Decided by the owner on 2026-12-09 in the phases review.

**Not chosen:**

- Keys in i2c.yaml only: Prose on what a seam catches and misses does not fit in a key
- A document only: No tool can read a command from it

---

### Where do the four new parts of a plan stand in the change folder?

> As four sections of `design.md`, before its Slices section: Seam map, Interface sheet, Libraries and Docs; the first line of each names its level

**Why:** recommendation: The cut works this way already: it is one decision in the ledger, and it stands written out as the Slices section of the design. Source: the brief of the test writer in `skills/slice-build/BRIEFS.md`. My judgement, not researched.

**Not chosen:**

- Each in a file of its own: `seam-map.md`, `interfaces.md`, `libraries.md` and `docs.md`: Four more files in every change, and each brief must name them, as it names the decisions file
- In the decisions file, printed by the ledger tool: The tool must store and print four new kinds of record, which is the most new code

---

### Where does a kept answer go when the repo lists no file for its written standards?

> `CODING_STANDARDS.md` at the root of the repo, which the code review reads by default

**Why:** recommendation: It needs no write to the config file, and the rule is on the list of the code review from the first day. Source: step 3 of `skills/code-review/SKILL.md`, which names the default standards files.

**Not chosen:**

- A file that the offer names, which the session then adds to `rules.written_standards`: The Idea phase must write the config file, in the form that config-form is changing
- The repo guide, `AGENTS.md`: The guide is read on every run, so each kept rule costs words there for good

---

### Where does a critical mark live, so that the decisions file can print it?

> As a record in the ledger, written by a command of the ledger tool and printed as a table under Product design of the decisions file

**Why:** The decisions file is printed from the ledger, and the owner corrects single marks at the plan gate, so a mark must be a record of its own.

**Not chosen:**

- As one choice of the agent whose text lists every marked behaviour: One text for many marks: a single mark could not be corrected, and no tool could read one
- As a line in the requirement of the spec: The mark would stay in the main spec after the archive, and the decisions file is printed from the ledger only

---

### How does the ledger hold the rows of the seam map?

> Each row is an entry of the scope architecture: a question to the owner for a row with a real alternative, in the form that says what each option catches and misses, and a choice of the agent for every other row

**Why:** The owner decided that the seam is settled at Architecture design and that only a row with a real alternative is asked, so each row needs its own entry at that level.

**Not chosen:**

- Each row keeps the scope of the slices: The decisions file would print a decision of Architecture design under Slices and tests
- One entry for the whole map: The owner could not answer one row, and one row could not be replaced alone

---

### How is a behaviour that no row of the seam map catches recorded?

> After the map is drawn, the agent holds each critical behaviour, and each answer of the owner that says what the code must do or hold, against the rows. Each gap gets an entry of its own: closed by a new row or a new scenario, or not proven by a test, with the reason

**Why:** An entry is printed in the decisions file, can take a doubt, and can be replaced when the owner wants the gap closed.

**Not chosen:**

- Only as a row of the table in the design: The decisions file and the plan gate would not show it

---

### Where does the library check live in the kit?

> In a method skill of its own, library-check, with its script beside the skill text, as the ledger tool stands beside its skill

**Why:** The check is side work like a prototype and a research run, and each of those is a skill of its own that any step can load.

**Not chosen:**

- Inside the research skill: The research skill writes cited notes from sources; a fixed script with a fixed sheet is another kind of work
- Inside the Idea skill: A refine, or a later phase that must check a changed version, could not load the check alone

---

### Which size does the reader of a library check have?

> Medium

**Why:** The reader makes a judgement on security and not only a lookup, and a change adds a library rarely, so the cost stays low.

**Not chosen:**

- Small, as a research run: The reader judges whether a look-alike name or a warning is a real risk, and a wrong all-clear is costly

---

### How does the Idea phase get the words for an interface?

> It loads the codebase-design skill when Program design starts the topic of the interfaces, before it writes the sheet

**Why:** The reference already lists the Idea phase as a user of that skill, and no file of the phase names it.

**Not chosen:**

- The Idea skill repeats the words of that skill: Two places would hold one vocabulary

---

### Does the write stage write the four sections in a repo whose own rule for the design does not name them?

> Yes, in every repo. The example config of the kit and the config of this repo gain a rule line that names the four sections

**Why:** The rule of a repo fixes the fields of a slice block, so that field needed the rule. A new section before the Slices section breaks no rule of an older repo.

**Not chosen:**

- Only where the rule of the repo names them, as with the field for the tests that a slice may affect: An older repo would get no interface sheet, and its test writer would work as before

---

### When do the two checks of the interface sheet run?

> In the stage Checks and gate, after the specs are written and before the plan commit

**Why:** The owner decided for before the plan gate, and the scenarios exist only after the write.

**Not chosen:**

- At the end of Program design: The scenarios are written in the write stage, so nothing is there to check the sheet against

---

### What form do the four lists for docs have?

> A fixed form in the Docs section of the design: four headings, New, Changed, Retired and Removed, each with one item per line or the word none. A New item names what a reader must learn and the doc that will say it. A Changed item names the behaviour and the words to search for. A Retired item is a name. A Removed item is a doc or a section of one

**Why:** A tool will search the docs for the words of Changed and Retired, and verify will fail on a retired name, so each item needs one fixed place.

**Not chosen:**

- Free prose: The tools of the Build change and of the Verify change must read the lists

---

### How does a kept answer reach the file of the written standards?

> As a capture in the run folder, which the write stage writes into the file and the plan commit carries

**Why:** The spec of the Idea phase says that the grill writes only the run folder, and the captures of a term and of a decision record already work this way.

---

### What does the Seam line of a slice hold?

> The name of each row of the seam map that the tests of the slice go through, word for word: one row in most slices, and two or more names with a semicolon between them where the tests of a slice go through more than one interface. A change folder from before, with no seam map, keeps its Seam line as an interface in words, and the build reads it as today

**Why:** The owner decided that a slice names a row of the map. The cut of this change holds three slices with tests at two interfaces, and the owner agreed each of those seams for those slices, so the rule must allow what this plan does.

**Not chosen:**

- The name of one row only, so that a slice with tests at two interfaces is cut into two slices: A slice would be cut by layer, and its first half would deliver nothing that a user sees
- The interface in words, as today, beside the map: Two texts for one seam, which can differ

---

### How does a test see what the script of the library check sends to a service?

> A saved answer holds the address that was called and the text that was sent. A replay takes a saved answer only when both equal what the script would send, and counts it as no answer otherwise. What the script sends in a header is not proven by a test

**Why:** The tests run with no network, so the only place where a test can see a request is the saved answer that the script accepts for it. A header cannot be seen there, and the code review of verify reads the one function that sends.

**Not chosen:**

- Nothing proves it: the tests run on saved answers, and a replay sends nothing: The plan says that only the package system, the name and the version leave the machine, and no test would notice a script that sends more

---

### How does a test see that a plan holds the four sections and that each Seam line names a row?

> The lint of the ledger tool checks both on a change folder: each name on a Seam line against the rows of the seam map, where the design holds one, and the four sections with their order, where the ledger is of the new form

**Why:** Both are forms that the build of every repo relies on, and a check by a tool holds where a written rule gets skipped. The write stage runs the lint on every change folder already.

**Not chosen:**

- The skill text says it, and a test reads the text: A test of the text shows that the rule is written, and a plan that breaks the rule would reach the build, where the test writer finds no row for its seam

---

### How does a test see that a kept answer is added to the file of written standards and that nothing of the file is lost?

> It is not proven by a test. The session writes the file by the skill text, the plan commit holds the change of the file, and the owner reads it at the plan gate

**Why:** The file of written standards has no fixed form across repos, so a tool could not place a rule safely in every one of them. The diff of the plan commit shows a lost line to the owner before anything is pushed.

**Not chosen:**

- A new command of the kit writes the rule into the file, with tests of its own: One more tool for a write of one sentence under a heading, in a file whose form each repo chooses for itself

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Which files hold the new text of the skills? | The seam file of the grill becomes the file of the seam map. A new file of the Idea skill holds the form of the four sections of the design. A new file of the grill holds the offer to keep an answer. The file of the levels says when each is made | agent |
| Which commands does the ledger tool gain for the critical marks? | Two: one adds a mark with its behaviour, its criterion and its why, and one drops a mark with a reason, and a dropped mark stays in the ledger. A new ledger starts with an empty list of marks. A ledger from before, with no such list, prints no table, so its decisions file stays as it is. The lint of the tool lists a mark whose behaviour is no requirement of the change | agent |
| What is the command line of the library check script? | One call for one library: the package system, the name, the version and a folder for the result. It writes the facts as JSON and the sheet as Markdown, with a flag on each bad fact and the source of its limit. Exit 0: the sheet is written. Exit 1: the registry does not know the name or the version. Exit 2: the call is wrong. Exit 3: a service gave no answer, and the sheet says which facts are unknown. It needs only Python and no library | agent |
| How does the ledger record that an answer became a rule? | The answer names rule as the document that it led to, beside the values for a term and a decision record. A later choice that the rule settles is recorded as settled by a rule, with the file of the rule | agent |
| What does the library sheet show, and which facts get a flag? | Five groups in a fixed order: real and the one meant, maintained, safe, comes with it, used by others. Five facts get a flag, each with the source of its limit: a last release older than 12 months, one maintainer only, a known vulnerability of the chosen version, no declared licence, and a version that its publisher withdrew or deprecated. A fact that no service gives reads as unknown and gets no flag | agent |
| In what form does the script of the library check save the answer of a service? | One JSON file for each call, in the folder answers of the result: the address that was called, the status code and the body. A call that names a folder of saved answers reads these files and calls no service, and a file that is missing counts as a service that gave no answer | agent |

### Which files hold the new text of the skills?

> The seam file of the grill becomes the file of the seam map. A new file of the Idea skill holds the form of the four sections of the design. A new file of the grill holds the offer to keep an answer. The file of the levels says when each is made

**Why:** A session reads a form only at the level that needs it, as it reads the file of the cut today.

**Not chosen:**

- Everything in the file of the levels: The file would pass the word limit of a skill file, and a session would load every form at every level

---

### Which commands does the ledger tool gain for the critical marks?

> Two: one adds a mark with its behaviour, its criterion and its why, and one drops a mark with a reason, and a dropped mark stays in the ledger. A new ledger starts with an empty list of marks. A ledger from before, with no such list, prints no table, so its decisions file stays as it is. The lint of the tool lists a mark whose behaviour is no requirement of the change

**Why:** Nothing is deleted from a ledger, and a change that is under way must still pass the check of its decisions file.

**Not chosen:**

- One general command for any kind of mark: No second kind of mark exists, and a general command would have no fixed criteria to refuse

---

### What is the command line of the library check script?

> One call for one library: the package system, the name, the version and a folder for the result. It writes the facts as JSON and the sheet as Markdown, with a flag on each bad fact and the source of its limit. Exit 0: the sheet is written. Exit 1: the registry does not know the name or the version. Exit 2: the call is wrong. Exit 3: a service gave no answer, and the sheet says which facts are unknown. It needs only Python and no library

**Why:** The codes follow the ledger tool: 0 for done, 1 for a refusal, 2 for a wrong call. A service that is down must not look like a library that does not exist.

**Not chosen:**

- One call for a whole dependency file: The plan checks one candidate at a time, before any dependency file names it

---

### How does the ledger record that an answer became a rule?

> The answer names rule as the document that it led to, beside the values for a term and a decision record. A later choice that the rule settles is recorded as settled by a rule, with the file of the rule

**Why:** The ledger already records which document an answer led to, and it already knows a choice that a rule settles.

**Not chosen:**

- No record: the rule stands only in the standards file: The decisions file could not show that an answer was kept

---

### What does the library sheet show, and which facts get a flag?

> Five groups in a fixed order: real and the one meant, maintained, safe, comes with it, used by others. Five facts get a flag, each with the source of its limit: a last release older than 12 months, one maintainer only, a known vulnerability of the chosen version, no declared licence, and a version that its publisher withdrew or deprecated. A fact that no service gives reads as unknown and gets no flag

**Why:** The research found a written limit for few facts only: 12 months for a release and more than one maintainer, both from the evaluation guide of the OpenSSF. The other three flags are facts that are bad by themselves. A short sheet is read, and a long one is not.

**Not chosen:**

- Every indicator that the research found, about sixty rows, each with a pass mark: Most indicators have no limit in any source, so most pass marks would be made up, and the owner would read sixty rows for each candidate

---

### In what form does the script of the library check save the answer of a service?

> One JSON file for each call, in the folder answers of the result: the address that was called, the status code and the body. A call that names a folder of saved answers reads these files and calls no service, and a file that is missing counts as a service that gave no answer

**Why:** The tests of the script run with no network on saved real answers, and three of their cases are told apart by the status code only: found, not found, and no answer.

**Not chosen:**

- The bodies only, one file for each service: A not found is a status code, so a body alone cannot replay the case of a name that the registry does not know

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | By capability, in nine slices. Slice 1, the tracer bullet: a critical mark, from the text of Product design through the ledger tool to the table in the decisions file. Slice 2: the seam map at Architecture design, with the rows as entries, the question for a row with a real alternative, and the check for a behaviour that no row catches. Slice 3: the four topics of Program design and the interface sheet, with the codebase-design skill loaded. Slice 4: the script of the library check. Slice 5: the library check as side work, the order of preference, and the libraries of a plan. Slice 6: an answer becomes a rule. Slice 7: a slice names a row of the seam map, and the write stage writes the four sections of the design, the lists for docs among them. Slice 8: the checks before the plan gate, what the plan gate shows, and the briefs of the writers. Slice 9: the reference documents and the tree check | agent |
| Test seam of the ledger tool: where do the tests of the critical marks and of the other new rules of the tool go? | The command line of the tool, on a scratch run folder: a test runs the command that adds a mark, then prints the decisions file, and reads the file and the exit code | owner |
| Test seam of the skill text: where do the tests of the new rules of the Idea phase go? | The text of each skill file and of the example config, read by a test: a test finds in the file of the levels the sentence that a row with a real alternative is a question | owner |
| Test seam of the library check: where do the tests of the script go, and what stands in for the three services? | The command line of the script, with saved answers of the services in a folder that an option of the script names; the answers are real ones, saved by the research | owner |
| Test seam of the reference documents: where do the tests of the changed stage texts go? | The tree check, run on a copy of the repo with one planted fault | owner |
| What happens to the open note on the missing test strategy, in the reference document of the Idea phase? | The note stays and is rewritten: it says that a repo has no test strategy document yet, and that the seam map picks its seams from the tests that the repo holds. The spec and the tree check ask for the words test strategy document in the note | agent |

### How is the change cut into slices?

> By capability, in nine slices. Slice 1, the tracer bullet: a critical mark, from the text of Product design through the ledger tool to the table in the decisions file. Slice 2: the seam map at Architecture design, with the rows as entries, the question for a row with a real alternative, and the check for a behaviour that no row catches. Slice 3: the four topics of Program design and the interface sheet, with the codebase-design skill loaded. Slice 4: the script of the library check. Slice 5: the library check as side work, the order of preference, and the libraries of a plan. Slice 6: an answer becomes a rule. Slice 7: a slice names a row of the seam map, and the write stage writes the four sections of the design, the lists for docs among them. Slice 8: the checks before the plan gate, what the plan gate shows, and the briefs of the writers. Slice 9: the reference documents and the tree check

**Why:** Each slice adds one capability and names a scenario that no earlier slice made true. Slice 1 crosses every layer that the change touches: the text that a session follows, the ledger tool and the printed decisions file.

**Not chosen:**

- By file: one slice for each skill file, one for the ledger tool, one for the script: A slice of one file makes no scenario true by itself, and the ledger tool and the skill text would meet only at the end

---

### Test seam of the ledger tool: where do the tests of the critical marks and of the other new rules of the tool go?

> The command line of the tool, on a scratch run folder: a test runs the command that adds a mark, then prints the decisions file, and reads the file and the exit code

**Why:** recommendation: Every test of the tool goes through its command line today, and you chose this seam for the ledger tool in the change before this one. Source: the ledger of that change in the archive.

**Not chosen:**

- The functions of the tool, called from the test: a test hands a ledger to the function that prints the decisions file: Misses: the command line, such as a missing option or a wrong exit code

---

### Test seam of the skill text: where do the tests of the new rules of the Idea phase go?

> The text of each skill file and of the example config, read by a test: a test finds in the file of the levels the sentence that a row with a real alternative is a question

**Why:** recommendation: About 250 tests of the repo read skill text today, and you chose this seam for the skill text in the change before this one. Source: the ledger of that change in the archive.

**Not chosen:**

- Headless sessions on a scratch repo: a session runs the Idea phase on a small idea, and the test reads the ledger and the plan that it wrote: Misses: a stable result: such a test is slow, costs tokens, and differs from run to run

---

### Test seam of the library check: where do the tests of the script go, and what stands in for the three services?

> The command line of the script, with saved answers of the services in a folder that an option of the script names; the answers are real ones, saved by the research

**Why:** recommendation: The tests must pass with no network, and a saved real answer shows the script the true form of each service. The option also lets a session print a sheet again from saved answers. My judgement, not researched.

**Not chosen:**

- The command line of the script against the live services: Misses: a stable result: the tests fail when the network or a service is down, and the values change with each release of a library
- The functions of the script, with a made-up answer for each call: Misses: the command line, and how the script reads a real answer

---

### Test seam of the reference documents: where do the tests of the changed stage texts go?

> The tree check, run on a copy of the repo with one planted fault

**Why:** recommendation: The tree check is what a maintainer and the CI run, and you chose this seam for the reference documents in the change before this one. Source: the ledger of that change in the archive.

**Not chosen:**

- A test that reads the documents by itself: Misses: what the tree check reports to a maintainer

---

### What happens to the open note on the missing test strategy, in the reference document of the Idea phase?

> The note stays and is rewritten: it says that a repo has no test strategy document yet, and that the seam map picks its seams from the tests that the repo holds. The spec and the tree check ask for the words test strategy document in the note

**Why:** This change builds the part of the test strategy that belongs to one change. The lasting part of a repo moved to the Build change, so a note that names it is still true, and a reader of the reference learns what is not there yet.

**Not chosen:**

- The note and its rule in the spec and in the tree check are removed: The reference would say nothing of the part that is still missing: the test strategy document of a repo and the work of the build on a critical behaviour come with later changes
