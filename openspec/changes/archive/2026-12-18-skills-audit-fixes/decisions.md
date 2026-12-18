# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### Is the length of a commit title removed, or kept as a guideline?

> A guideline: the commit skill says to aim at a first line of 72 characters or fewer, orders no count, and the review of verify reports no title for its length

**Doubt:** A repo that wants a hard limit on the title loses the report of verify, because the review now reports no title length for any repo.

### How far is the general testing knowledge in codebase-design and tdd trimmed?

> Cut the section Designing for testability of codebase-design, and cut the code examples of tests.md and mocking.md of tdd; keep every rule sentence, every list of marks of a good and a bad test, and the notes that are special to Go and Python

**Doubt:** The code examples may be what keeps a test writer from tests that lean on mocks, and nothing measured a test writer with and without them.

### Where does the definition of the owner kind scope stand?

> In the grilling skill, in the sentence that lists the five kinds of decision of the owner

**Doubt:** The owner was told that the definition would stand beside the two definitions of the owner-gate skill, and may prefer the three in one place.

### Under which type do a runnable check and the sub-agents of design-it-twice stand, now that the owner set their sizes?

> Both stand under Write to a plan, at medium: each writes what a brief describes, a check or a draft of an interface, and judges nothing

**Doubt:** The proposal that the owner saw listed the runnable check under Run and compare and design-it-twice under Design, so the owner may read the new sorting as a change of the answer on the five types.

## Changed in the build

### Does the description line of the grilling skill get the chat scope too?

- **Before:** How is the rule one question per message worded?: In the chat, one question per message, never a batch, apart from the two batches that the skill names today. With Plannotator on, the questions of a round that can be asked now go in one Inbox message, as The question block of the inbox skill says
- **Now:** Scope the line: the sentence of the rule inside the skill stays as worded (In the chat, one question per message, never a batch, apart from the two batches that the skill names today; with Plannotator on, the questions of a round that can be asked now go in one Inbox message, as The question block of the inbox skill says), the description line of the grilling skill ends 'per message in the chat', and the sentence of the domain-modeling skill that sums up the form gets the same words
- **Decided by:** owner

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| What happens to the 400-word cap in the two review briefs? | Remove the cap from both briefs | owner |
| How does the grilling skill state the rule one question per message? | For the chat only, and the Inbox sends the questions of a round together | owner |
| Where do the skills find the glossary? | The key repo.glossary first, then the old lookup | owner |
| Does the owner kind scope get a definition for the session? | Yes, the definition that the writers have | owner |
| Which of the eight small edits of the audit go in? | All eight | owner |
| What happens to the length rule of the commit title? | It stops being a rule: verify reports no title length and no question is asked about it | owner |
| Which size do the sub-agents of design-it-twice get? | I want to discuss a set of sizes. One for each type of task where we try and save tokens when possible without loosing quality | owner |
| How should one size for each type of task be built? | Types in the table, the three sizes stay | owner |
| Which types of task does the table of sizes hold? | Five types | owner |
| Which size do the sub-agents of design-it-twice get? | Medium | owner |
| Does the sub-agent that runs the commands of verify stay at medium? | Move to small | owner |
| Do all readers of verify stay at large? | All stay at large | owner |
| Is the length of a commit title removed, or kept as a guideline? | A guideline: the commit skill says to aim at a first line of 72 characters or fewer, orders no count, and the review of verify reports no title for its length | agent |
| How far is the general testing knowledge in codebase-design and tdd trimmed? | Cut the section Designing for testability of codebase-design, and cut the code examples of tests.md and mocking.md of tdd; keep every rule sentence, every list of marks of a good and a bad test, and the notes that are special to Go and Python | agent |
| Which type holds the reader of a library check and the reader that tidies the debt log? | Both stand under Judge: the debt reader at large as today, the reader of a library check at medium as a named exception | agent |
| Under which type do a runnable check and the sub-agents of design-it-twice stand, now that the owner set their sizes? | Both stand under Write to a plan, at medium: each writes what a brief describes, a check or a draft of an interface, and judges nothing | agent |

### What happens to the 400-word cap in the two review briefs?

> Remove the cap from both briefs

**Why:** Remove the cap

**Not chosen:**

- Keep the cap: The cap pulls against the order to list every place and to quote the hunk

---

### How does the grilling skill state the rule one question per message?

> For the chat only, and the Inbox sends the questions of a round together

**Why:** Chat only, the Inbox sends a round together. Please note that in the thread Improve reporting I am changing the behavior how messages are written altogether. They will go through a tool.

**Not chosen:**

- Leave the rule with no scope: A model can settle on one Inbox message for each question

---

### Where do the skills find the glossary?

> The key repo.glossary first, then the old lookup

**Why:** The key first, then the old lookup

**Not chosen:**

- The key repo.glossary only: A repo with a glossary and no key loses its readers

---

### Does the owner kind scope get a definition for the session?

> Yes, the definition that the writers have

**Why:** Use the writers' definition for the session too

**Not chosen:**

- No definition: The widest of the five kinds can stop a run on a routine choice

---

### Which of the eight small edits of the audit go in?

> All eight

**Why:** All eight: remove the booster line from diagnosing-bugs; drop the story of the nested trial and keep the refusal text; move the two size notes out of the docs and merge briefs; count the PR body words with a command; name other skills' files as the X.md of the skill; group unclear changes yourself and say so, ask only for owner-staged files; move the fixture section of library-check to a maintainer doc; trim the general testing knowledge in codebase-design and tdd.

**Not chosen:**

- None: The flags stay

---

### What happens to the length rule of the commit title?

> It stops being a rule: verify reports no title length and no question is asked about it

**Why:** i have noticed that the verify step usually trigger on commit message length. I want to remove that rule. Maybe we can convert it into a guideline, but i don't want questions about it anymore.

**Not chosen:**

- Keep the rule: Each long title costs the owner one question, because the flow never amends

---

### Which size do the sub-agents of design-it-twice get?

> I want to discuss a set of sizes. One for each type of task where we try and save tokens when possible without loosing quality

**Why:** I want to discuss a set of sizes. One for each type of task where we try and save tokens when possible without loosing quality

**Not chosen:**

- A size from the table of sizes: A size must be picked
- No size, the model of the session: Three or more sub-agents run on the model of the session

---

### How should one size for each type of task be built?

> Types in the table, the three sizes stay

**Why:** recommendation: It gives one size for each type with no change of the config file. A key for each type can follow when a project needs one. My judgement, not researched.

**Not chosen:**

- One config key for each type: The three keys of today go away: a new config version, a migration step for every repo, and a breaking change for a repo that sets global.models
- Types in the table, and a key for each type on top: Two ways to set a model, and new keys still mean a new config version and a migration step

---

### Which types of task does the table of sizes hold?

> Five types

**Why:** recommendation: The moves that can save tokens are inside the pairs that three types would merge. My judgement, not researched.

**Not chosen:**

- Three types, one for each size: A role that only runs commands and a role that writes code share one type, so neither can move alone

---

### Which size do the sub-agents of design-it-twice get?

> Medium

**Why:** recommendation: Each sub-agent explores one direction under a fixed constraint, and the judging stays with the session. My judgement, not researched.

**Not chosen:**

- Large: Three or more Opus runs for a step whose result the session judges again

---

### Does the sub-agent that runs the commands of verify stay at medium?

> Move to small

**Why:** It seems to be a simple enough tasks that haiku would be good enough.

**Not chosen:**

- Stay at medium: No saving

---

### Do all readers of verify stay at large?

> All stay at large

**Why:** It is important that a more capable model performs the verification of a lesser model. The build is done with sonnet so it should stay at opus

**Not chosen:**

- The comparing readers move to medium: Nothing shows that Sonnet finds what Opus finds there, and a missed stale sentence reaches the pull request
- Measure first, then decide: The trial costs about eight reader runs, and the plan waits for it

---

### Is the length of a commit title removed, or kept as a guideline?

> A guideline: the commit skill says to aim at a first line of 72 characters or fewer, orders no count, and the review of verify reports no title for its length

**Why:** The owner wants no question about the length, and named a guideline as a way. A guideline that no check reports gives both.

**Not chosen:**

- Removed: no skill names a length: Titles would grow with nothing that says what a good length is, and the owner named a guideline as a way

---

### How far is the general testing knowledge in codebase-design and tdd trimmed?

> Cut the section Designing for testability of codebase-design, and cut the code examples of tests.md and mocking.md of tdd; keep every rule sentence, every list of marks of a good and a bad test, and the notes that are special to Go and Python

**Why:** The audit flags the files as knowledge that a current model has. The test writer runs at the size large. The rules stay, and the examples in three languages are the part that restates what the model knows. Not measured.

**Not chosen:**

- Cut the section of codebase-design only: The two tdd files hold most of the words, so the trim would save little
- Remove tests.md and mocking.md whole: The files also hold the rules on when a mock is allowed, which the test writer is ordered to read

---

### Which type holds the reader of a library check and the reader that tidies the debt log?

> Both stand under Judge: the debt reader at large as today, the reader of a library check at medium as a named exception

**Why:** The owner asked to save tokens where quality allows, and both roles keep the size that they run at today.

**Not chosen:**

- The reader of a library check moves to large with its type: A move up costs tokens, and nothing shows that the reader needs it

---

### Under which type do a runnable check and the sub-agents of design-it-twice stand, now that the owner set their sizes?

> Both stand under Write to a plan, at medium: each writes what a brief describes, a check or a draft of an interface, and judges nothing

**Why:** The owner asked for one size for each type of task. With this sorting only the reader of a library check differs from its type, and it judges facts about a library, not the work of a writer.

**Not chosen:**

- The runnable check stays under Run and compare and design-it-twice under Design, each as an exception to the size of its type: Run and compare is small and Design is large after the owner's answers, so two of the five types would hold a role of another size, and one size for each type would no longer hold

---

### Critical behaviours

No behaviour of this change is marked as critical.

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Test seam: where do the tests of the part The review briefs go? | Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file | rule |
| Test seam: where do the tests of the part The question rule go? | Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file | rule |
| Test seam: where do the tests of the part The glossary lookup go? | Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file | rule |
| Test seam: where do the tests of the part The definition of scope go? | Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file | rule |
| Test seam: where do the tests of the part The sizes of the sub-agents go? | Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file | rule |
| Test seam: where do the tests of the part The commit title guideline go? | Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file | rule |
| Test seam: where do the tests of the part The small edits go? | Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file | rule |

### Test seam: where do the tests of the part The review briefs go?

> Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file

**Why:** The requirement The suite holds no word test settles it. The tree check still proves that each link of the changed files resolves.

---

### Test seam: where do the tests of the part The question rule go?

> Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file

**Why:** The requirement The suite holds no word test settles it. The tree check still proves that each link of the changed files resolves.

---

### Test seam: where do the tests of the part The glossary lookup go?

> Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file

**Why:** The requirement The suite holds no word test settles it. The tree check still proves that each link of the changed files resolves.

---

### Test seam: where do the tests of the part The definition of scope go?

> Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file

**Why:** The requirement The suite holds no word test settles it. The tree check still proves that each link of the changed files resolves.

---

### Test seam: where do the tests of the part The sizes of the sub-agents go?

> Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file

**Why:** The requirement The suite holds no word test settles it. The tree check still proves that each link of the changed files resolves.

---

### Test seam: where do the tests of the part The commit title guideline go?

> Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file

**Why:** The requirement The suite holds no word test settles it. The tree check still proves that each link of the changed files resolves.

---

### Test seam: where do the tests of the part The small edits go?

> Not proven by a test: the part is text of skills, of a spec and of the docs, and the suite holds no test that searches the prose of a Markdown file

**Why:** The requirement The suite holds no word test settles it. The tree check still proves that each link of the changed files resolves.

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Where does the definition of the owner kind scope stand? | In the grilling skill, in the sentence that lists the five kinds of decision of the owner | agent |
| Where does the section on saving fixtures of the library check go? | Into the maintainer guide, maintainer/README.md, as a section of its own | agent |
| How does the pr skill count the prose words of a body? | With one shell line on the body file: the lines of the note box and the fenced code blocks are cut with sed, and wc -w counts the rest | agent |
| Which columns does the table of sizes hold? | Type of task, What the sub-agent does, Size, Default model, Roles: one row for each of the five types | agent |
| Does the description line of the grilling skill get the chat scope too? | Scope the line: the sentence of the rule inside the skill stays as worded (In the chat, one question per message, never a batch, apart from the two batches that the skill names today; with Plannotator on, the questions of a round that can be asked now go in one Inbox message, as The question block of the inbox skill says), the description line of the grilling skill ends 'per message in the chat', and the sentence of the domain-modeling skill that sums up the form gets the same words | owner |

### Where does the definition of the owner kind scope stand?

> In the grilling skill, in the sentence that lists the five kinds of decision of the owner

**Why:** Every session that asks the owner loads the grilling skill, and that skill is the home of the five kinds. The briefs of the writers keep their own sentence, because a brief is the whole prompt of a sub-agent.

**Not chosen:**

- In the owner-gate skill, beside the definitions of public contract and breaking: A session in a grill or in a build has not loaded the owner-gate skill, so the definition would not stand in front of it when it decides whether a choice stops the run

---

### Where does the section on saving fixtures of the library check go?

> Into the maintainer guide, maintainer/README.md, as a section of its own

**Why:** The maintainer guide is the document that a maintainer of the kit reads, and no session loads it with a skill.

**Not chosen:**

- Into a README file inside the fixture folder: The tests read the folders of the fixture folder, and a file there that is no case is one more thing for them to skip

---

### How does the pr skill count the prose words of a body?

> With one shell line on the body file: the lines of the note box and the fenced code blocks are cut with sed, and wc -w counts the rest

**Why:** The number is an indicator, so one line that any shell runs is enough to make it exact.

**Not chosen:**

- With a new script in the folder of the pr skill: A script needs tests and a spec for a number that is an indicator only

---

### Which columns does the table of sizes hold?

> Type of task, What the sub-agent does, Size, Default model, Roles: one row for each of the five types

**Why:** The owner asked for one size for each type of task, so the type is the row.

**Not chosen:**

- The table of today with a column for the type: The table of today has one row for each size, so two types would share a row and no type would have a row of its own

---

### Does the description line of the grilling skill get the chat scope too?

> Scope the line: the sentence of the rule inside the skill stays as worded (In the chat, one question per message, never a batch, apart from the two batches that the skill names today; with Plannotator on, the questions of a round that can be asked now go in one Inbox message, as The question block of the inbox skill says), the description line of the grilling skill ends 'per message in the chat', and the sentence of the domain-modeling skill that sums up the form gets the same words

**Why:** recommendation: It is three words, and it is the owner's answer on the rule

**Not chosen:**

- Leave the line: only the sentence of the rule inside the skill carries the scope: Every session still sees the rule with no scope before it loads the skill

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Four slices of text only, one for each group of parts: the sizes of the sub-agents; the review briefs and the commit title guideline; the question rule, the glossary lookup and the definition of scope; the small edits | agent |

### How is the change cut into slices?

> Four slices of text only, one for each group of parts: the sizes of the sub-agents; the review briefs and the commit title guideline; the question rule, the glossary lookup and the definition of scope; the small edits

**Why:** Each slice is one commit that a reader can review alone, and the parts of a slice change the same files or the same rule.

**Not chosen:**

- One slice for the whole change: One commit of some thirty files is hard to review and to revert in part
- One slice for each of the seven parts: Seven commits for text edits, three of them of one or two sentences
