# Decisions

The context tool printed this file from the log. Do not edit it: the next print writes it again.

## Least confident

### How does the review cut find the parts of a built change?

> From the commits since the plan gate, along the working branch: a tests commit with the trailer Tests-For: S<n> and the code commit after it make slice S<n>; a commit with Text-Only: S<n> makes S<n>; the docs commit after the last slice makes the docs pass; the commits between two report commits after the build report make one fix round; what a person or an agent changed by hand in a merge of the default branch makes a part of its own; what the merge itself brought stands in no part; any other commit joins the part before it; a commit that changes only the change folder joins no part

**Doubt:** A fix round with no report commit before the next one, or a build that stopped and resumed, would merge two rounds into one part. The review then shows a wider part, and nothing is lost.

### How does gates.json record the verdicts of up to three reviews?

> The result record gains a list approved with the kinds (code, tests, docs) whose newest review is approved. A new review of a kind takes that kind off the list, and a kind that a fix did not touch keeps its approval. The outcome reviewed and the commit are written when every kind that was sent is on the list and no review waits for a verdict; the commit is the head that the newest reviews showed

**Doubt:** The session keeps the list from skill text. A session that forgets to take a kind off the list after a new review would pass the gate too early.

## Changed in the build

### Which of the three reviews does Ship send when a change has no file of that kind?

- **Before:** Only the reviews whose patch holds a file; the gate waits for those
- **Now:** Only the reviews whose patch holds a file; the gate waits for those. One exception: when a later code patch holds only record files of the change folder and another review is sent, no code review goes out, the approval stays, and a message names those files
- **Decided by:** agent

### Who writes the three guides, and who sends them?

- **Before:** One fresh sub-agent per review, at the size medium, all three started together, writes the guide and its message, item included, and runs the guide check. The session sends the reviews that passed, in the order code, tests, docs, each as a reply to the one before
- **Now:** One fresh sub-agent per review, at the size medium, all three started together, writes the guide and its message, item included, and runs the guide check. The session sends the reviews in the order code, tests, docs, each as a reply to the one before. When one guide fails the check twice, the run stops, tells the owner and sends none of them
- **Decided by:** agent

### What is the interface of the review cut?

- **Before:** ship.py review --base <branch> --change <name> --out <folder> [--since <commit>]: writes code.patch, tests.patch and docs.patch into the folder, each only when it holds a file, and parts.json with each part (prefix, name, first and last commit, files with their kind and line counts); prints one line per patch written, review: <kind> <n> files; exit 0 when it wrote at least one patch, exit 1 when there is nothing to review, exit 2 on a refusal (no change folder, no commit with a slice trailer, a --since that is no ancestor of the head, an --out inside the repo, a name that git could read as an option) with one line on standard error that starts with ship:
- **Now:** ship.py review --base <branch> --change <name> --out <folder> [--since <commit>] [--test-files <pattern>]...: writes code.patch, tests.patch and docs.patch into the folder, each only when it holds a file, and parts.json with each part (prefix, name, first and last commit, files with their kind and line counts); prints one line per patch written, review: <kind> <n> files; exit 0 when it wrote at least one patch, exit 1 when there is nothing to review, exit 2 on a refusal (no change folder, no commit with a slice trailer, a --since that is no ancestor of the head, an --out inside the repo, a name that git could read as an option, --test-files where i2c.yaml states repo.commands.test_files, or neither of the two) with one line on standard error that starts with ship:
- **Decided by:** agent

### What is the interface of the guide check?

- **Before:** ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread <name> [--later]: prints one line per fault, guide: <fault>, and exits 1 on a fault, 0 with none, 2 when a file cannot be read or the guide is no JSON. It finds a file placed in no chapter or twice, a file the patch lacks, a note outside one hunk, more than ten chapters, a table, a numbered list or a fenced block in a text, a chapter named by a number, an intent of more than one line, a title with no thread name, a diagram with no Legend box, and a message whose first line does not name its kind in bold or that does not hold one action item naming the kind. At the kind code it also finds an overview outside 200 to 400 words or without its four headings; a section Your comments before them is allowed and not counted. With --later the lower word limit and the four headings do not apply
- **Now:** ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread <name> [--later]: prints one line per fault, guide: <fault>, and exits 1 on a fault, 0 with none, 2 when a file cannot be read or the guide is no JSON. It finds a file placed in no chapter or twice, a file the patch lacks, a note outside one hunk, more than ten chapters, a table, a numbered list or a fenced block in a text, a chapter named by a number, an intent of more than one line, a title with no thread name, a diagram with no Legend box, and a message whose first line does not name its kind in bold or that does not hold one action item naming the kind. At the kind code it also finds an overview outside 200 to 400 words or without its four headings; a section Your comments before them is allowed and not counted. With --later the lower word limit and the four headings do not apply. It also finds a guide that is JSON and badly built: no object, no sections, a part of the wrong type or a missing field
- **Decided by:** agent

### How does the review cut sort a file into the code, test and docs patch?

- **Before:** Tests: a path that matches repo.commands.test_files of i2c.yaml; docs: a path that the Docs section of design.md names in a code span, or that only docs commits of the build changed; code: every other path; the change folder goes into the code patch with no prefix
- **Now:** Tests: a path that matches repo.commands.test_files of i2c.yaml, or, in a repo whose i2c.yaml states no such key, a pattern given with --test-files; docs: a path that the Docs section of design.md names in a code span, or that only docs commits of the build changed; code: every other path; the change folder goes into the code patch with no prefix
- **Decided by:** agent

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| What comes first and what comes last in a guided review of a built change? | The important additions and changes first, and the less important things, such as docs and tests, last | owner |
| Which shape does a guided review of a built change take? | None of the three as asked. After seven rounds of mock reviews the owner settled: slices in the order of the build with the critical mark in the title, code and skill text first, then what verify changed, the plan and the records; the tests and the docs each in a guided review of their own; the gate passes when all three are approved. The whole form is evidence/05-form-rounds/the-form.md. | owner |
| What does the final review show with Plannotator off? | The chat summary in the order of the code overview: where the risk is, what differs from the plan, what is open, then the chapters of the three reviews | agent |
| Which writing rules of the rounds hold in each of the three reviews? | All of them: title form, one-line intent, no table, no numbered list, no Mermaid in a text, chapters named and never numbered, the shared map with tags, legend and its explanation | agent |
| How are the reviews after your first verdict cut: a review after feedback, and a review of commits made after an approval? | Cut them the same way: a code, a test and a docs review of what changed, each sent only when it holds a file | owner |
| Do the writing rules of the rounds also hold for the guided review of the plan gate? | Yes: the Markdown rules, the title form, the one-line intent and chapters named, not numbered | owner |
| Which chapters does the guided review of the plan gate hold? | Proposal and design first (the proposal on top), then one chapter for each spec file, in the order of the first slice that delivers it, each naming the slice of each requirement; then decisions; then tasks and the ledger last | owner |
| What must the message beside each review say about what the review is? | Its first line names, in bold, which of the three reviews it is (code, tests or docs), whether it is the first review, a review after feedback or a review of commits after an approval, the commits it covers, and which earlier review it replaces | agent |
| Which files are linked beside a guided review? | At the plan gate, one message before the review attaches the proposal, the design, the decisions, the tasks and each spec file, each with a link whose label says what it is. At the final review, the message with the explained file and the slice summaries stays as it is, and one message before the docs review attaches each document that the docs review shows | agent |
| How many items that wait on the owner does the final review put in the thread? | One for each review that was sent, and its first line names the review: give your verdict on the code review, on the test review or on the docs review of the change | agent |
| Where do the reasons for the review and the owner's comments stand in the overview of a code review? | The section Where the risk is opens with one bullet for each criterion of the gate that held. The section What is open lists each open lead. In a review after feedback, a section Your comments stands before every other section of each review that holds a change made for a comment | agent |
| What does the last chapter of the plan gate's review hold, now that the change folder holds no ledger? | The tasks and the evidence. The decisions chapter before it also holds each file that a capture of the Idea phase wrote, such as a decision record or the glossary | agent |
| Which of the three reviews does Ship send when a change has no file of that kind? | Only the reviews whose patch holds a file; the gate waits for those. One exception: when a later code patch holds only record files of the change folder and another review is sent, no code review goes out, the approval stays, and a message names those files | agent |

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

### What does the final review show with Plannotator off?

> The chat summary in the order of the code overview: where the risk is, what differs from the plan, what is open, then the chapters of the three reviews

**Why:** The four sections that the owner chose are the content of the review, whatever shows it. Recommended: The chat summary in the order of the code overview: where the risk is, what differs from the plan, what is open, then the chapters of the three reviews

**Not chosen:**

- The chat summary as today: It drops the order that the owner settled in the rounds

---

### Which writing rules of the rounds hold in each of the three reviews?

> All of them: title form, one-line intent, no table, no numbered list, no Mermaid in a text, chapters named and never numbered, the shared map with tags, legend and its explanation

**Why:** The owner approved the test and docs reviews of round 7 with these rules in place. Recommended: All of them: title form, one-line intent, no table, no numbered list, no Mermaid in a text, chapters named and never numbered, the shared map with tags, legend and its explanation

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

**Why:** The owner's note on the cut of later reviews: the message must make it extremely clear what the review is. The note was cut off, so this is my reading of it. Recommended: Its first line names, in bold, which of the three reviews it is (code, tests or docs), whether it is the first review, a review after feedback or a review of commits after an approval, the commits it covers, and which earlier review it replaces

**Not chosen:**

- Only the title of the guide says it: The owner asked that the message make it extremely clear

---

### Which files are linked beside a guided review?

> At the plan gate, one message before the review attaches the proposal, the design, the decisions, the tasks and each spec file, each with a link whose label says what it is. At the final review, the message with the explained file and the slice summaries stays as it is, and one message before the docs review attaches each document that the docs review shows

**Why:** The owner asked for all the change files as links on 2026-12-18. The spec writing-for-owner already asks for a file with a diagram at every review, and names no message that carries it at a gate.

**Not chosen:**

- Only the files that hold a diagram: The owner asked for all the change files, and has to guess which file is missing
- Nothing more than today: The guided review shows a diagram of a Markdown file as text, which is what the owner reported

---

### How many items that wait on the owner does the final review put in the thread?

> One for each review that was sent, and its first line names the review: give your verdict on the code review, on the test review or on the docs review of the change

**Why:** The released rule gives each review that asks a verdict one item, and the session closes it when that verdict arrives. With three reviews, three items with the same words would not tell them apart.

**Not chosen:**

- One for the whole gate, on the last review: It stays open until all three verdicts are in, and does not say which review still waits

---

### Where do the reasons for the review and the owner's comments stand in the overview of a code review?

> The section Where the risk is opens with one bullet for each criterion of the gate that held. The section What is open lists each open lead. In a review after feedback, a section Your comments stands before every other section of each review that holds a change made for a comment

**Why:** The released specs say that the criteria decide what the overview puts first, that it lists the open leads, and that a review after feedback opens with each comment. The four sections of the owner keep their order.

**Not chosen:**

- The four sections only: The specs of Ship ask that the criteria and the comments come first

---

### What does the last chapter of the plan gate's review hold, now that the change folder holds no ledger?

> The tasks and the evidence. The decisions chapter before it also holds each file that a capture of the Idea phase wrote, such as a decision record or the glossary

**Why:** The owner put the tasks and the ledger last. The log now stays outside the repo, so the ledger file is gone, and the order of the owner stands for the rest.

**Not chosen:**

- The tasks alone: The evidence and the files of the captures stand in the plan commit too, and every file needs a chapter

---

### Which of the three reviews does Ship send when a change has no file of that kind?

> Only the reviews whose patch holds a file; the gate waits for those. One exception: when a later code patch holds only record files of the change folder and another review is sent, no code review goes out, the approval stays, and a message names those files

**Why:** The owner's answer in the fix round after verify pass 1, on a fix that changes only the record files: Yes, name those files in a message and keep my approval. The rest stands as it was decided.

**Not chosen:**

- As decided before the build: Only the reviews whose patch holds a file; the gate waits for those: It does not hold what the owner answered

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| The ship tool cuts a built change into its review patches | public-contract | The skills of every repo that uses the plugin call the command by its options, exit codes and file names, and a file that the cut loses is approved unseen. | agent |
| The ship tool checks a guide before it is sent | public-contract | The writers and the session call the command by its options and exit codes, and a wrong refusal stops the final review. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| How does the flow tell which files go to the docs review, in any repo? | The files that the plan's Docs section names, plus each file that only the docs commits of the build changed | owner |
| Which parts does the change have? | Five parts: the review cut (a command of the ship tool that cuts the built change into its parts and writes the code, test and docs patches), the guide check (a command of the ship tool that checks a guide and its message against its patch and the writing rules), the brief of the guide writer (a file of the owner-gate skill that holds the form), the text of the gates (owner-gate, ship and inbox skills: three reviews, three verdicts, the plan gate's chapters and rules), and the reference docs | agent |
| Test seam of the review cut: where do its tests go? | The command line of the ship tool, run as a process on a temporary git repo with a built change, as maintainer/test_ship_tool.py does | agent |
| Test seam of the guide check: where do its tests go? | The command line of the ship tool, run as a process with a patch, a guide and a message body in a temporary folder | agent |
| Test seam of the brief and the text of the gates: where do their tests go? | Not proven by a test: they are skill text, which the suite does not test by its words; verify's readers read them, and the guide check proves the form of what a writer sends | agent |
| How does the review cut find the parts of a built change? | From the commits since the plan gate, along the working branch: a tests commit with the trailer Tests-For: S<n> and the code commit after it make slice S<n>; a commit with Text-Only: S<n> makes S<n>; the docs commit after the last slice makes the docs pass; the commits between two report commits after the build report make one fix round; what a person or an agent changed by hand in a merge of the default branch makes a part of its own; what the merge itself brought stands in no part; any other commit joins the part before it; a commit that changes only the change folder joins no part | agent |
| How does gates.json record the verdicts of up to three reviews? | The result record gains a list approved with the kinds (code, tests, docs) whose newest review is approved. A new review of a kind takes that kind off the list, and a kind that a fix did not touch keeps its approval. The outcome reviewed and the commit are written when every kind that was sent is on the list and no review waits for a verdict; the commit is the head that the newest reviews showed | agent |
| Gap: which answers of the owner does no seam catch? | Not proven by a test: that the gate passes only when every kind is approved, the order code, tests, docs, the three items and their words, the files linked beside a review, the plan gate's chapters, and the later reviews cut the same way; the session carries them out from skill text. The guide check catches the kind on the first line of the message, its item, and the writing rules | agent |
| Who writes the three guides, and who sends them? | One fresh sub-agent per review, at the size medium, all three started together, writes the guide and its message, item included, and runs the guide check. The session sends the reviews in the order code, tests, docs, each as a reply to the one before. When one guide fails the check twice, the run stops, tells the owner and sends none of them | agent |
| How does the review cut sort a file into the code, test and docs patch? | Tests: a path that matches repo.commands.test_files of i2c.yaml, or, in a repo whose i2c.yaml states no such key, a pattern given with --test-files; docs: a path that the Docs section of design.md names in a code span, or that only docs commits of the build changed; code: every other path; the change folder goes into the code patch with no prefix | agent |

### How does the flow tell which files go to the docs review, in any repo?

> The files that the plan's Docs section names, plus each file that only the docs commits of the build changed

**Why:** recommendation: It needs no new key, and the plan and the docs commits already say which files are docs. A missed file lands in the code review, which is the safe side.

**Not chosen:**

- A new key in i2c.yaml with path patterns of the docs, like the test file patterns: A new key raises the config version, with a migration step for every repo
- Plannotator's own rule (Markdown files and docs folders), with no exception for skill text: In this repo every skill text would land in the docs review, which your rounds put in the code review

---

### Which parts does the change have?

> Five parts: the review cut (a command of the ship tool that cuts the built change into its parts and writes the code, test and docs patches), the guide check (a command of the ship tool that checks a guide and its message against its patch and the writing rules), the brief of the guide writer (a file of the owner-gate skill that holds the form), the text of the gates (owner-gate, ship and inbox skills: three reviews, three verdicts, the plan gate's chapters and rules), and the reference docs

**Why:** Rounds 1 to 7 ran on a cut script and a check script; both are mechanical and testable, and the writer keeps only the text. Recommended: Five parts: the review cut (a command of the ship tool that cuts the built change into its parts and writes the code, test and docs patches), the guide check (a command of the ship tool that checks a guide and its message against its patch and the writing rules), the brief of the guide writer (a file of the owner-gate skill that holds the form), the text of the gates (owner-gate, ship and inbox skills: three reviews, three verdicts, the plan gate's chapters and rules), and the reference docs

**Not chosen:**

- The same without the two commands: the writer cuts the patches and checks its guide by hand from the brief: In the rounds every guide needed a script for the cut and a check before the send; a writer by hand misplaces files and breaks the Markdown rules

---

### Test seam of the review cut: where do its tests go?

> The command line of the ship tool, run as a process on a temporary git repo with a built change, as maintainer/test_ship_tool.py does

**Why:** The repo tests the ship tool at its command line only, with a real git repo and no stand-in. Recommended: The command line of the ship tool, run as a process on a temporary git repo with a built change, as maintainer/test_ship_tool.py does

---

### Test seam of the guide check: where do its tests go?

> The command line of the ship tool, run as a process with a patch, a guide and a message body in a temporary folder

**Why:** The same seam as the other commands of the ship tool. Recommended: The command line of the ship tool, run as a process with a patch, a guide and a message body in a temporary folder

---

### Test seam of the brief and the text of the gates: where do their tests go?

> Not proven by a test: they are skill text, which the suite does not test by its words; verify's readers read them, and the guide check proves the form of what a writer sends

**Why:** The rule of the repo for skill text, as in every change before. Recommended: Not proven by a test: they are skill text, which the suite does not test by its words; verify's readers read them, and the guide check proves the form of what a writer sends

---

### How does the review cut find the parts of a built change?

> From the commits since the plan gate, along the working branch: a tests commit with the trailer Tests-For: S<n> and the code commit after it make slice S<n>; a commit with Text-Only: S<n> makes S<n>; the docs commit after the last slice makes the docs pass; the commits between two report commits after the build report make one fix round; what a person or an agent changed by hand in a merge of the default branch makes a part of its own; what the merge itself brought stands in no part; any other commit joins the part before it; a commit that changes only the change folder joins no part

**Why:** The trailers have a fixed form that the build checks at each commit. The December plan did not say what a merge does, and did not say where a commit with no trailer goes, so such a commit could have been missing from every review.

**Not chosen:**

- The same with no rule for a merge: A build branch takes in the default branch often, and the review would then show the work of other changes as if it were this one
- From the list of commits in build-report.md: The report is prose written by the session; a parser of it breaks on a change of wording

---

### How does gates.json record the verdicts of up to three reviews?

> The result record gains a list approved with the kinds (code, tests, docs) whose newest review is approved. A new review of a kind takes that kind off the list, and a kind that a fix did not touch keeps its approval. The outcome reviewed and the commit are written when every kind that was sent is on the list and no review waits for a verdict; the commit is the head that the newest reviews showed

**Why:** The December plan asked that all reviews are approved at one head. After feedback only the kinds that changed are sent again, so the others could never reach the new head and the gate would never pass.

**Not chosen:**

- The list holds only kinds approved at one same head: After a fix of one test the owner would have to approve the code again, although no code changed
- Three result records, one per review: ship.py and the push check read one result record today; three records change every reader

---

### Gap: which answers of the owner does no seam catch?

> Not proven by a test: that the gate passes only when every kind is approved, the order code, tests, docs, the three items and their words, the files linked beside a review, the plan gate's chapters, and the later reviews cut the same way; the session carries them out from skill text. The guide check catches the kind on the first line of the message, its item, and the writing rules

**Why:** These are steps of the session written in skill text; no tool decides them.

---

### Who writes the three guides, and who sends them?

> One fresh sub-agent per review, at the size medium, all three started together, writes the guide and its message, item included, and runs the guide check. The session sends the reviews in the order code, tests, docs, each as a reply to the one before. When one guide fails the check twice, the run stops, tells the owner and sends none of them

**Why:** The owner's answer in the fix round after verify pass 1, on a review that cannot be made in the right form: Yes, stop and tell me. The rest stands as it was decided.

**Not chosen:**

- As decided before the build: One fresh sub-agent per review, at the size medium, all three started together, writes the guide and its message, item included, and runs the guide ...: It does not hold what the owner answered

---

### How does the review cut sort a file into the code, test and docs patch?

> Tests: a path that matches repo.commands.test_files of i2c.yaml, or, in a repo whose i2c.yaml states no such key, a pattern given with --test-files; docs: a path that the Docs section of design.md names in a code span, or that only docs commits of the build changed; code: every other path; the change folder goes into the code patch with no prefix

**Why:** The owner's answer in the fix round after verify pass 2, on a project whose settings do not say which files are tests: Use the usual patterns of the project's language. The rest stands as it was decided.

**Not chosen:**

- As decided before the build: Tests: a path that matches repo.commands.test_files of i2c.yaml only; docs and code as above: It does not hold what the owner answered

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Where does the first part start, and what does the change folder chapter show? | The parts start after the parent of the first commit that carries Tests-For: S1 or Text-Only: S1; the change folder diff runs from that parent to the head, with no prefix, in the code patch; with --since, both start at the given commit | agent |
| Where do the new files and texts stand? | The two commands in skills/slice-build/ship.py; the form of a guided review and the brief of its writer in skills/owner-gate/REVIEW.md, linked from SKILL.md of that skill; the steps of the final review in RESULT-GATE.md and of the plan gate in PLAN-GATE.md; the record in SKILL.md; the stage in skills/ship/SKILL.md; the items and who sends in skills/inbox/SKILL.md; the files beside a review in skills/writing-for-owner/SKILL.md; the tests in maintainer/test_ship_review.py and maintainer/test_ship_guide_check.py | agent |
| What is the interface of the review cut? | ship.py review --base <branch> --change <name> --out <folder> [--since <commit>] [--test-files <pattern>]...: writes code.patch, tests.patch and docs.patch into the folder, each only when it holds a file, and parts.json with each part (prefix, name, first and last commit, files with their kind and line counts); prints one line per patch written, review: <kind> <n> files; exit 0 when it wrote at least one patch, exit 1 when there is nothing to review, exit 2 on a refusal (no change folder, no commit with a slice trailer, a --since that is no ancestor of the head, an --out inside the repo, a name that git could read as an option, --test-files where i2c.yaml states repo.commands.test_files, or neither of the two) with one line on standard error that starts with ship: | agent |
| What is the interface of the guide check? | ship.py guide-check --patch <file> --guide <file> --body <file> --kind code\|tests\|docs\|plan --thread <name> [--later]: prints one line per fault, guide: <fault>, and exits 1 on a fault, 0 with none, 2 when a file cannot be read or the guide is no JSON. It finds a file placed in no chapter or twice, a file the patch lacks, a note outside one hunk, more than ten chapters, a table, a numbered list or a fenced block in a text, a chapter named by a number, an intent of more than one line, a title with no thread name, a diagram with no Legend box, and a message whose first line does not name its kind in bold or that does not hold one action item naming the kind. At the kind code it also finds an overview outside 200 to 400 words or without its four headings; a section Your comments before them is allowed and not counted. With --later the lower word limit and the four headings do not apply. It also finds a guide that is JSON and badly built: no object, no sections, a part of the wrong type or a missing field | agent |

### Where does the first part start, and what does the change folder chapter show?

> The parts start after the parent of the first commit that carries Tests-For: S1 or Text-Only: S1; the change folder diff runs from that parent to the head, with no prefix, in the code patch; with --since, both start at the given commit

**Why:** The first slice commit marks the end of the plan by the build's own rule, so no new record is needed. Recommended: The parts start after the parent of the first commit that carries Tests-For: S1 or Text-Only: S1; the change folder diff runs from that parent to the head, with no prefix, in the code patch; with --since, both start at the given commit

**Kept:** The first slice commit still marks the end of the plan, and the diff of the change folder still stands in the code patch with no prefix.

**Not chosen:**

- From a plan gate commit that gates.json would have to record: gates.json records no commit of the plan gate today

---

### Where do the new files and texts stand?

> The two commands in skills/slice-build/ship.py; the form of a guided review and the brief of its writer in skills/owner-gate/REVIEW.md, linked from SKILL.md of that skill; the steps of the final review in RESULT-GATE.md and of the plan gate in PLAN-GATE.md; the record in SKILL.md; the stage in skills/ship/SKILL.md; the items and who sends in skills/inbox/SKILL.md; the files beside a review in skills/writing-for-owner/SKILL.md; the tests in maintainer/test_ship_review.py and maintainer/test_ship_guide_check.py

**Why:** Release 0.15.0 split the owner-gate skill into one file per gate, so the texts of December have new places.

**Not chosen:**

- The form in RESULT-GATE.md: The plan gate follows the same form, and a session at one gate reads no sentence of the file of the other gate

---

### What is the interface of the review cut?

> ship.py review --base <branch> --change <name> --out <folder> [--since <commit>] [--test-files <pattern>]...: writes code.patch, tests.patch and docs.patch into the folder, each only when it holds a file, and parts.json with each part (prefix, name, first and last commit, files with their kind and line counts); prints one line per patch written, review: <kind> <n> files; exit 0 when it wrote at least one patch, exit 1 when there is nothing to review, exit 2 on a refusal (no change folder, no commit with a slice trailer, a --since that is no ancestor of the head, an --out inside the repo, a name that git could read as an option, --test-files where i2c.yaml states repo.commands.test_files, or neither of the two) with one line on standard error that starts with ship:

**Why:** The owner's answer in the fix round after verify pass 2, on a project whose settings do not say which files are tests: Use the usual patterns of the project's language. The tool cannot know the language, so the session gives the patterns with --test-files.

**Not chosen:**

- As decided before the build: ship.py review --base <branch> --change <name> --out <folder> [--since <commit>]: writes code.patch, tests.patch and docs.patch into the folder, each ...: It does not hold what the owner answered

---

### What is the interface of the guide check?

> ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread <name> [--later]: prints one line per fault, guide: <fault>, and exits 1 on a fault, 0 with none, 2 when a file cannot be read or the guide is no JSON. It finds a file placed in no chapter or twice, a file the patch lacks, a note outside one hunk, more than ten chapters, a table, a numbered list or a fenced block in a text, a chapter named by a number, an intent of more than one line, a title with no thread name, a diagram with no Legend box, and a message whose first line does not name its kind in bold or that does not hold one action item naming the kind. At the kind code it also finds an overview outside 200 to 400 words or without its four headings; a section Your comments before them is allowed and not counted. With --later the lower word limit and the four headings do not apply. It also finds a guide that is JSON and badly built: no object, no sections, a part of the wrong type or a missing field

**Why:** The owner's answer in the fix round after verify pass 1, on a badly built file: Yes, keep it, write it into the plan and add tests. The rest stands as it was decided.

**Not chosen:**

- As decided before the build: ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread <name> [--later]: prints one line per fault, ...: It does not hold what the owner answered

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Eight slices: S1 the review cut of the slices of a built change into code and test patches with the change folder, the tracer bullet; S2 the docs pass and the fix rounds as parts, the docs patch, and --since; S3 merges of the default branch and commits with no trailer; S4 the guide check of the placement; S5 the guide check of the writing rules, the item and --later; S6 the form and the brief of the writer, text only; S7 the final review in skill text, text only; S8 the plan gate in skill text, text only | agent |

### How is the change cut into slices?

> Eight slices: S1 the review cut of the slices of a built change into code and test patches with the change folder, the tracer bullet; S2 the docs pass and the fix rounds as parts, the docs patch, and --since; S3 merges of the default branch and commits with no trailer; S4 the guide check of the placement; S5 the guide check of the writing rules, the item and --later; S6 the form and the brief of the writer, text only; S7 the final review in skill text, text only; S8 the plan gate in skill text, text only

**Why:** S1 crosses the one code layer end to end with the least behaviour, and each later slice adds one capability. The merges are a capability of their own. The two gates now have a file each, so each gets its slice.

**Not chosen:**

- The six slices of December, with the new points added to them: The slice of the gate texts would change six skill files for two gates at once
