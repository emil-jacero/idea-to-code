# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### How does the review cut find the parts of a built change?

> From the commits after the plan gate: a tests commit with the trailer Tests-For: S<n> and the code commit after it make slice S<n>, a commit with Text-Only: S<n> makes S<n>, the docs commit after the last slice makes the docs pass, and the commits between two report commits after the build report make one fix round; a commit that changes only the change folder joins no part

**Doubt:** A fix round with no report commit before the next one, or a build that stopped and resumed, would merge two rounds into one part or cut a slice in two.

### How does the review cut sort a file into the code, test and docs patch?

> Tests: a path that matches repo.commands.test_files of i2c.yaml; docs: a path that the Docs section of design.md names in a code span, or that only docs commits of the build changed; code: every other path; the change folder goes into the code patch with no prefix

**Doubt:** The code spans of the Docs section also hold search words that are no paths, so only spans that name a changed file may count, and a doc named in prose without a code span is missed.

### What is the interface of the guide check?

> ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread <name>: prints one line per fault, guide: <fault>, and exits 1 on a fault, 0 with none, 2 when a file cannot be read or the guide is no JSON; faults: a file of the patch placed in no chapter or twice, a file that the patch lacks, a note outside one hunk, more than 10 chapters, a table, a numbered list or a fenced block in the overview or a chapter text, the word chapter followed by a number, an intent of more than one line, a title that does not start with the thread name and a colon, a first line of the body that does not name its kind in bold, a diagram without a Legend box, and at the kind code an overview outside 200 to 400 words or without its four headings

**Doubt:** A check of 200 to 400 words and four headings may refuse a good overview of a tiny change, and the writer would pad it to pass.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| What comes first and what comes last in a guided review of a built change? | The important additions and changes first, and the less important things, such as docs and tests, last | owner |
| Which shape does a guided review of a built change take? | None of the three as asked. After seven rounds of mock reviews the owner settled: slices in the order of the build with the critical mark in the title, code and skill text first, then what verify changed, the plan and the records; the tests and the docs each in a guided review of their own; the gate passes when all three are approved. The whole form is evidence/05-form-rounds/the-form.md. | owner |
| Which of the three reviews does Ship send when a change has no file of that kind? | Only the reviews whose patch holds a file; the gate waits for those | agent |
| What does the final review show with Plannotator off? | The chat summary in the order of the code overview: where the risk is, what differs from the plan, what is open, then the chapters of the three reviews | agent |
| Which writing rules of the rounds hold in each of the three reviews? | All of them: title form, one-line intent, no table, no numbered list, no Mermaid in a text, chapters named and never numbered, the shared map with tags, legend and its explanation | agent |
| How are the reviews after your first verdict cut: a review after feedback, and a review of commits made after an approval? | Cut them the same way: a code, a test and a docs review of what changed, each sent only when it holds a file | owner |
| Do the writing rules of the rounds also hold for the guided review of the plan gate? | Yes: the Markdown rules, the title form, the one-line intent and chapters named, not numbered | owner |
| Which chapters does the guided review of the plan gate hold? | Proposal and design first (the proposal on top), then one chapter for each spec file, in the order of the first slice that delivers it, each naming the slice of each requirement; then decisions; then tasks and the ledger last | owner |
| What must the message beside each review say about what the review is? | Its first line names, in bold, which of the three reviews it is (code, tests or docs), whether it is the first review, a review after feedback or a review of commits after an approval, the commits it covers, and which earlier review it replaces | agent |

### What comes first and what comes last in a guided review of a built change?

> The important additions and changes first, and the less important things, such as docs and tests, last

**Why:** The owner's words: "The begining of a review should contain the important additions or changes and the end of the review should contain the less important things like Docs and Tests"

**Not chosen:**

- The order of the build, each slice with its tests: The reader passes every test before the next piece of code

---

### Which shape does a guided review of a built change take?

> None of the three as asked. After seven rounds of mock reviews the owner settled: slices in the order of the build with the critical mark in the title, code and skill text first, then what verify changed, the plan and the records; the tests and the docs each in a guided review of their own; the gate passes when all three are approved. The whole form is evidence/05-form-rounds/the-form.md.

**Why:** The owner shaped the form in rounds 1 to 7 and approved round 7 in its three parts on 2026-12-17.

**Not chosen:**

- Slices in order of importance, each with its tests: Each chapter still ends with about 500 lines of tests before the next piece of code, so the tests are not at the end
- Code and skill text first, slice by slice in order of importance, then the tests, then the documentation: The tests of a slice stand far from its code, so each code chapter has to name its tests
- By behaviour, each file once as it stands at the end: It drops the chapter for each slice that you decided on 10 December, and a comment on a line no longer names the slice that wrote it

---

### Which of the three reviews does Ship send when a change has no file of that kind?

> Only the reviews whose patch holds a file; the gate waits for those

**Why:** A review with no file has nothing to approve, and the gate rule counts the reviews that were sent.

**Not chosen:**

- All three, an empty one with a line that says so: An empty review costs the owner an Approve that says nothing

---

### What does the final review show with Plannotator off?

> The chat summary in the order of the code overview: where the risk is, what differs from the plan, what is open, then the chapters of the three reviews

**Why:** The four sections that the owner chose are the content of the review, whatever shows it.

**Not chosen:**

- The chat summary as today: It drops the order that the owner settled in the rounds

---

### Which writing rules of the rounds hold in each of the three reviews?

> All of them: title form, one-line intent, no table, no numbered list, no Mermaid in a text, chapters named and never numbered, the shared map with tags, legend and its explanation

**Why:** The owner approved the test and docs reviews of round 7 with these rules in place.

**Not chosen:**

- Only in the code review: The test and docs reviews were approved with the same rules

---

### How are the reviews after your first verdict cut: a review after feedback, and a review of commits made after an approval?

> Cut them the same way: a code, a test and a docs review of what changed, each sent only when it holds a file

**Why:** The owner took the recommendation, with a note: the message that sends the review must make it extremely clear what it is (the note was cut off after 'if it is').

**Not chosen:**

- One review of what changed, all kinds together: Tests and docs come back mixed with code, which the rounds moved apart

---

### Do the writing rules of the rounds also hold for the guided review of the plan gate?

> Yes: the Markdown rules, the title form, the one-line intent and chapters named, not numbered

**Why:** The owner took the recommendation, with a note on the chapters of the plan gate: one chapter for the proposal and the design first, the proposal first, then the specs split by slice; the owner asked for critique.

**Not chosen:**

- No: the plan gate stays as it is: The plan gate keeps tables that Plannotator shows as raw pipes

---

### Which chapters does the guided review of the plan gate hold?

> Proposal and design first (the proposal on top), then one chapter for each spec file, in the order of the first slice that delivers it, each naming the slice of each requirement; then decisions; then tasks and the ledger last

**Why:** The owner took the recommendation, with a note: split the specs by their containing folder, not by file, so by concern (one chapter per capability folder under specs/).

**Not chosen:**

- Proposal and design first, then one chapter for all the specs, whose text lists the requirements slice by slice; then decisions; then tasks and the ledger last: One long chapter with every spec file in it

---

### What must the message beside each review say about what the review is?

> Its first line names, in bold, which of the three reviews it is (code, tests or docs), whether it is the first review, a review after feedback or a review of commits after an approval, the commits it covers, and which earlier review it replaces

**Why:** The owner's note on the cut of later reviews: the message must make it extremely clear what the review is. The note was cut off, so this is my reading of it.

**Not chosen:**

- Only the title of the guide says it: The owner asked that the message make it extremely clear

---

### Critical behaviours

No behaviour of this change is marked as critical.

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| How does the flow tell which files go to the docs review, in any repo? | The files that the plan's Docs section names, plus each file that only the docs commits of the build changed | owner |
| Which parts does the change have? | Five parts: the review cut (a command of the ship tool that cuts the built change into its parts and writes the code, test and docs patches), the guide check (a command of the ship tool that checks a guide and its message against its patch and the writing rules), the brief of the guide writer (a file of the owner-gate skill that holds the form), the text of the gates (owner-gate, ship and inbox skills: three reviews, three verdicts, the plan gate's chapters and rules), and the reference docs | agent |
| How does the review cut find the parts of a built change? | From the commits after the plan gate: a tests commit with the trailer Tests-For: S<n> and the code commit after it make slice S<n>, a commit with Text-Only: S<n> makes S<n>, the docs commit after the last slice makes the docs pass, and the commits between two report commits after the build report make one fix round; a commit that changes only the change folder joins no part | agent |
| How does the review cut sort a file into the code, test and docs patch? | Tests: a path that matches repo.commands.test_files of i2c.yaml; docs: a path that the Docs section of design.md names in a code span, or that only docs commits of the build changed; code: every other path; the change folder goes into the code patch with no prefix | agent |
| How does gates.json record the verdicts of up to three reviews? | The result record gains a list approved, with the kinds (code, tests, docs) that the owner approved at the head that the reviews showed; the outcome reviewed and the commit are written only when every review that was sent is approved at that head | agent |
| Who writes the three guides? | One fresh sub-agent per review, at the size medium, all three started together, each with the brief and its own patch; the session sends the three in the order code, tests, docs after the guide check passes | agent |
| Test seam of the review cut: where do its tests go? | The command line of the ship tool, run as a process on a temporary git repo with a built change, as maintainer/test_ship_tool.py does | agent |
| Test seam of the guide check: where do its tests go? | The command line of the ship tool, run as a process with a patch, a guide and a message body in a temporary folder | agent |
| Test seam of the brief and the text of the gates: where do their tests go? | Not proven by a test: they are skill text, which the suite does not test by its words; verify's readers read them, and the guide check proves the form of what a writer sends | agent |
| Gap: which answers of the owner does no seam catch? | Not proven by a test: that the gate passes only when every review sent is approved, the order code, tests, docs, the plan gate's chapter layout, and the later reviews cut the same way; the session carries them out from skill text. The guide check catches the kind on the first line of the message and the writing rules. | agent |

### How does the flow tell which files go to the docs review, in any repo?

> The files that the plan's Docs section names, plus each file that only the docs commits of the build changed

**Why:** recommendation: It needs no new key, and the plan and the docs commits already say which files are docs. A missed file lands in the code review, which is the safe side.

**Not chosen:**

- A new key in i2c.yaml with path patterns of the docs, like the test file patterns: A new key raises the config version, with a migration step for every repo
- Plannotator's own rule (Markdown files and docs folders), with no exception for skill text: In this repo every skill text would land in the docs review, which your rounds put in the code review

---

### Which parts does the change have?

> Five parts: the review cut (a command of the ship tool that cuts the built change into its parts and writes the code, test and docs patches), the guide check (a command of the ship tool that checks a guide and its message against its patch and the writing rules), the brief of the guide writer (a file of the owner-gate skill that holds the form), the text of the gates (owner-gate, ship and inbox skills: three reviews, three verdicts, the plan gate's chapters and rules), and the reference docs

**Why:** Rounds 1 to 7 ran on a cut script and a check script; both are mechanical and testable, and the writer keeps only the text.

**Not chosen:**

- The same without the two commands: the writer cuts the patches and checks its guide by hand from the brief: In the rounds every guide needed a script for the cut and a check before the send; a writer by hand misplaces files and breaks the Markdown rules

---

### How does the review cut find the parts of a built change?

> From the commits after the plan gate: a tests commit with the trailer Tests-For: S<n> and the code commit after it make slice S<n>, a commit with Text-Only: S<n> makes S<n>, the docs commit after the last slice makes the docs pass, and the commits between two report commits after the build report make one fix round; a commit that changes only the change folder joins no part

**Why:** The trailers are written by the build with a fixed form and checked at each commit, so they are the stable record of the parts.

**Not chosen:**

- From the list of commits in build-report.md: The report is prose written by the session; a parser of it breaks on a change of wording

---

### How does the review cut sort a file into the code, test and docs patch?

> Tests: a path that matches repo.commands.test_files of i2c.yaml; docs: a path that the Docs section of design.md names in a code span, or that only docs commits of the build changed; code: every other path; the change folder goes into the code patch with no prefix

**Why:** The owner's answer on the docs review, and the test file patterns the repo already keeps.

**Not chosen:**

- Plannotator's own kinds: It puts skill text in docs, against the rounds

---

### How does gates.json record the verdicts of up to three reviews?

> The result record gains a list approved, with the kinds (code, tests, docs) that the owner approved at the head that the reviews showed; the outcome reviewed and the commit are written only when every review that was sent is approved at that head

**Why:** The readers of the outcome and the commit keep working as they are, and a session that starts again sees which reviews still wait.

**Not chosen:**

- Three result records, one per review: ship.py and the push check read one result record today; three records change every reader

---

### Who writes the three guides?

> One fresh sub-agent per review, at the size medium, all three started together, each with the brief and its own patch; the session sends the three in the order code, tests, docs after the guide check passes

**Why:** The three reviews are apart by design, and three writers run at once.

**Not chosen:**

- One sub-agent writes all three: Three guides in one context: the rounds took one writer about six minutes per review

---

### Test seam of the review cut: where do its tests go?

> The command line of the ship tool, run as a process on a temporary git repo with a built change, as maintainer/test_ship_tool.py does

**Why:** The repo tests the ship tool at its command line only, with a real git repo and no stand-in.

---

### Test seam of the guide check: where do its tests go?

> The command line of the ship tool, run as a process with a patch, a guide and a message body in a temporary folder

**Why:** The same seam as the other commands of the ship tool.

---

### Test seam of the brief and the text of the gates: where do their tests go?

> Not proven by a test: they are skill text, which the suite does not test by its words; verify's readers read them, and the guide check proves the form of what a writer sends

**Why:** The rule of the repo for skill text, as in every change before.

---

### Gap: which answers of the owner does no seam catch?

> Not proven by a test: that the gate passes only when every review sent is approved, the order code, tests, docs, the plan gate's chapter layout, and the later reviews cut the same way; the session carries them out from skill text. The guide check catches the kind on the first line of the message and the writing rules.

**Why:** These are steps of the session written in skill text; no tool decides them.

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| What is the interface of the review cut? | ship.py review --base <branch> --change <name> --out <folder> [--since <commit>]: writes code.patch, tests.patch and docs.patch into the folder, each only when it holds a file, and parts.json with each part (prefix, name, first and last commit, files with their kind and line counts); prints one line per patch written, review: <kind> <n> files; exit 0 when it wrote at least one patch, exit 1 when there is nothing to review, exit 2 on a refusal (no change folder, no commit with a slice trailer, a --since that is no ancestor of the head, an --out inside the repo, a name that git could read as an option) with one line on standard error that starts with ship: | agent |
| Where does the first part start, and what does the change folder chapter show? | The parts start after the parent of the first commit that carries Tests-For: S1 or Text-Only: S1; the change folder diff runs from that parent to the head, with no prefix, in the code patch; with --since, both start at the given commit | agent |
| What is the interface of the guide check? | ship.py guide-check --patch <file> --guide <file> --body <file> --kind code\|tests\|docs\|plan --thread <name>: prints one line per fault, guide: <fault>, and exits 1 on a fault, 0 with none, 2 when a file cannot be read or the guide is no JSON; faults: a file of the patch placed in no chapter or twice, a file that the patch lacks, a note outside one hunk, more than 10 chapters, a table, a numbered list or a fenced block in the overview or a chapter text, the word chapter followed by a number, an intent of more than one line, a title that does not start with the thread name and a colon, a first line of the body that does not name its kind in bold, a diagram without a Legend box, and at the kind code an overview outside 200 to 400 words or without its four headings | agent |
| Where do the new files and texts stand? | The two commands in skills/slice-build/ship.py; the brief of the writer in skills/owner-gate/REVIEW.md, read by each writer and by the session at the plan gate; the gate text in skills/owner-gate/SKILL.md, skills/ship/SKILL.md and skills/inbox/SKILL.md; the tests in maintainer/test_ship_review.py and maintainer/test_ship_guide_check.py | agent |

### What is the interface of the review cut?

> ship.py review --base <branch> --change <name> --out <folder> [--since <commit>]: writes code.patch, tests.patch and docs.patch into the folder, each only when it holds a file, and parts.json with each part (prefix, name, first and last commit, files with their kind and line counts); prints one line per patch written, review: <kind> <n> files; exit 0 when it wrote at least one patch, exit 1 when there is nothing to review, exit 2 on a refusal (no change folder, no commit with a slice trailer, a --since that is no ancestor of the head, an --out inside the repo, a name that git could read as an option) with one line on standard error that starts with ship:

**Why:** It follows the other commands of the ship tool: one line per result, exit 2 for a refusal with a ship: line.

---

### Where does the first part start, and what does the change folder chapter show?

> The parts start after the parent of the first commit that carries Tests-For: S1 or Text-Only: S1; the change folder diff runs from that parent to the head, with no prefix, in the code patch; with --since, both start at the given commit

**Why:** The first slice commit marks the end of the plan by the build's own rule, so no new record is needed.

**Not chosen:**

- From a plan gate commit that gates.json would have to record: gates.json records no commit of the plan gate today

---

### What is the interface of the guide check?

> ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread <name>: prints one line per fault, guide: <fault>, and exits 1 on a fault, 0 with none, 2 when a file cannot be read or the guide is no JSON; faults: a file of the patch placed in no chapter or twice, a file that the patch lacks, a note outside one hunk, more than 10 chapters, a table, a numbered list or a fenced block in the overview or a chapter text, the word chapter followed by a number, an intent of more than one line, a title that does not start with the thread name and a colon, a first line of the body that does not name its kind in bold, a diagram without a Legend box, and at the kind code an overview outside 200 to 400 words or without its four headings

**Why:** Each fault is one that a round showed or a rule the owner set; the check runs before every send.

---

### Where do the new files and texts stand?

> The two commands in skills/slice-build/ship.py; the brief of the writer in skills/owner-gate/REVIEW.md, read by each writer and by the session at the plan gate; the gate text in skills/owner-gate/SKILL.md, skills/ship/SKILL.md and skills/inbox/SKILL.md; the tests in maintainer/test_ship_review.py and maintainer/test_ship_guide_check.py

**Why:** The ship tool already holds the commands of Ship, and the owner-gate skill holds the gates; the tests follow the names of the repo.

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Six slices: S1 the review cut of the slices of a built change into code and test patches with the change folder (tracer bullet: git history to patch files through the command line); S2 the docs pass and the fix rounds as parts, the docs patch by the Docs section and the docs-only commits, and --since; S3 the guide check of the placement (each file once, notes in one hunk, at most 10 chapters); S4 the guide check of the writing rules (no table, numbered list or fence in a text, no chapter number, one-line intent, title form, the kind on the first line of the body, a legend in each diagram, the overview of the code review); S5 the brief of the writer, text only; S6 the gates in skill text (three reviews and their order, the approved list of the result record, later reviews cut the same way, the plan gate's chapters and rules, the message that names its kind), text only | agent |

### How is the change cut into slices?

> Six slices: S1 the review cut of the slices of a built change into code and test patches with the change folder (tracer bullet: git history to patch files through the command line); S2 the docs pass and the fix rounds as parts, the docs patch by the Docs section and the docs-only commits, and --since; S3 the guide check of the placement (each file once, notes in one hunk, at most 10 chapters); S4 the guide check of the writing rules (no table, numbered list or fence in a text, no chapter number, one-line intent, title form, the kind on the first line of the body, a legend in each diagram, the overview of the code review); S5 the brief of the writer, text only; S6 the gates in skill text (three reviews and their order, the approved list of the result record, later reviews cut the same way, the plan gate's chapters and rules, the message that names its kind), text only

**Why:** S1 crosses the one code layer end to end with the least behaviour; each later slice adds one capability; the text slices follow the tools they name.
