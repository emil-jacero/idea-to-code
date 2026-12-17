# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### Which parts of the idea command does a run not always need?

> Only the rules of a refine, the section A written change

**Doubt:** A repo with a tracker or a store reads the paragraph on the track in every run, and a later count may show that the two small parts were worth a file of their own.

### What does the size line measure?

> The characters of the body, with 20,000 as the figure

**Doubt:** Skill text with many paths and code spans may hold more than one token for 4 characters, so a body of 20,000 characters may be well over 5k tokens.

### How is the owner-gate skill divided into files?

> SKILL.md keeps what every load needs, and one file for each gate holds the whole procedure of that gate, from the check of its criteria to the owner's answer

**Doubt:** Two other works rewrite the steps of Apply a gate before this build starts, and the new text may not divide by gate as cleanly as the text of today.

### Which file of the owner-gate skill holds the section Push and draft?

> PLAN-GATE.md, the file of the plan gate

**Doubt:** One missed pointer to Push and draft sends a session to a file that no longer holds the section, and no test finds a pointer that is written in words.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| What is the aim of the split of the large skill files? | Move only what some runs do not need | owner |
| Which skills does the split take? | owner-gate, idea and ledger | owner |
| What takes the place of the ledger skill in the pick? | After the release of the context system, check how sessions read that reference file | owner |
| Does the kit watch the size of a SKILL.md after the split? | The check prints each size over the figure, and fails nothing | owner |
| Which parts of the owner-gate skill does a run not always need? | The rules of one gate: a session at the plan gate does not need the rules of the result gate, a session at the result gate does not need those of the plan gate, and the two checks before a build and before a push need neither | agent |
| Which parts of the idea command does a run not always need? | Only the rules of a refine, the section A written change | agent |
| What does the size line measure? | The characters of the body, with 20,000 as the figure | agent |
| Which files does the size line cover? | Each SKILL.md under skills/, its body without the front matter | agent |

### What is the aim of the split of the large skill files?

> Move only what some runs do not need

**Why:** recommendation: A part that every run needs saves nothing when it moves. Source: the sizes by section in the first draft of the run.

**Not chosen:**

- Also move parts by stage, so that each loads when its stage starts: A part that every run needs costs the same tokens from another file
- Bring every skill under 5k tokens: Parts that every run needs must move, with the risk that a session does not read them

---

### Which skills does the split take?

> owner-gate, idea and ledger

**Why:** The owner ticked owner-gate, idea and ledger and gave no reason. A later answer of the owner replaced the pick of ledger.

**Not chosen:**

- owner-gate and idea: Four large files stay as they are
- All six: ship and slice-build hold almost nothing that a run can do without, and another work replaces the ledger tool

---

### What takes the place of the ledger skill in the pick?

> After the release of the context system, check how sessions read that reference file

**Why:** recommendation: A split of a skill that another work removes would be thrown away. My judgement, from the branch of that work.

**Not chosen:**

- Nothing, drop the pick: The largest file of the kit is never looked at

---

### Does the kit watch the size of a SKILL.md after the split?

> The check prints each size over the figure, and fails nothing

**Why:** recommendation: The figure is a rule of thumb, so it informs and does not block. My judgement, not researched.

**Not chosen:**

- No check: The files grow back unseen
- A test fails over the figure: A writer may cut a rule to reach a number

---

### Which parts of the owner-gate skill does a run not always need?

> The rules of one gate: a session at the plan gate does not need the rules of the result gate, a session at the result gate does not need those of the plan gate, and the two checks before a build and before a push need neither

**Why:** Each load of the skill is for one gate or for a check, never for both gates. Source: the description line of the skill, which names the four points.

**Not chosen:**

- Also the record of a gate, which is written only when a gate ends: Both gates end with the record, and the push check reads it, so every load of the skill needs it

---

### Which parts of the idea command does a run not always need?

> Only the rules of a refine, the section A written change

**Why:** The refine section is the one large part that most runs of the Idea phase never use. Source: the route table of the command, which sends only the name of a written change there.

**Not chosen:**

- Also the design-question step and the paragraph on the track: Each holds about 1,000 characters, and a file of its own costs a pointer and one more read for a saving of about 250 tokens
- Also the section Start the run: Every new run and every resume needs it, and only a refine does not

---

### What does the size line measure?

> The characters of the body, with 20,000 as the figure

**Why:** A count of characters needs no library and is the same on every machine. It stands for 5k tokens at 4 characters a token, which is an assumption of the plan: the documentation gives no rate.

**Not chosen:**

- The words of the body, with 3,700 as the figure: Skill text is full of paths and code spans, which a count of words reads as one word each
- The tokens of the body, counted with a tokenizer library: A new library is a new dependency, and a rule of thumb needs no exact count

---

### Which files does the size line cover?

> Each SKILL.md under skills/, its body without the front matter

**Why:** The figure of the documentation is for the body of SKILL.md only. Source: the evidence note on the size guidance.

**Not chosen:**

- Also each reference file: The documentation sets no limit for a reference file, which costs nothing until it is read

---

### Critical behaviours

No behaviour of this change is marked as critical.

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| How is the owner-gate skill divided into files? | SKILL.md keeps what every load needs, and one file for each gate holds the whole procedure of that gate, from the check of its criteria to the owner's answer | agent |
| Where do the rules of a refine go? | A new file REFINE.md beside SKILL.md, linked from the route table of SKILL.md | agent |
| In which form does the tree check print the sizes? | One line for each file over the figure, starting with NOTE, after the lines of the checks and before the summary line; it is no check, and the exit code and the summary do not count it | agent |
| Where do the tests of the size line go? | The command line of the tree check, run on a copy of the tree: it catches a line for a file over the figure, no line for a file at or under it, a front matter that is not counted and an exit code that stays; it misses whether 20,000 characters is near 5k tokens | agent |
| Where do the tests of the new file of the idea folder go? | The command line of the tree check, run on a copy of the tree that holds skills/idea/REFINE.md: it catches a failure on that file; it misses what the file says | agent |
| Where do the tests of the text of the owner-gate skill go? | Not proven by a test: the rule of the repo bars a test of prose; the tree check still fails on a link that does not resolve | rule |
| Where do the tests of the text of the idea command go? | Not proven by a test: the rule of the repo bars a test of prose; the tree check still fails on a link that does not resolve | rule |

### How is the owner-gate skill divided into files?

> SKILL.md keeps what every load needs, and one file for each gate holds the whole procedure of that gate, from the check of its criteria to the owner's answer

**Why:** A session at a gate then reads SKILL.md and one more file, each from top to bottom. The documentation advises one level of reference files, linked from SKILL.md. Source: the evidence note on the size guidance.

**Not chosen:**

- SKILL.md keeps the numbered steps, and each step points into a file of the gate for its own sentences: A session would jump between two files inside one numbered procedure, and could miss a step
- One reference file holds the details of both gates: A session at one gate would still read the rules of the other gate, which is what the split is to save

---

### Where do the rules of a refine go?

> A new file REFINE.md beside SKILL.md, linked from the route table of SKILL.md

**Why:** Only a file that no other route reads saves the tokens. Source: the list of allowed files in the tree check.

**Not chosen:**

- Into WRITE.md, which holds the write stage: Every run of the Idea phase reads WRITE.md, so the rules of a refine would still load in every run

---

### In which form does the tree check print the sizes?

> One line for each file over the figure, starting with NOTE, after the lines of the checks and before the summary line; it is no check, and the exit code and the summary do not count it

**Why:** The owner's answer is that the check prints each size and fails nothing. A line of its own kind keeps the lines of the checks as they are. Source: the main function of the tree check.

**Not chosen:**

- One line that lists every file over the figure: One long line is harder to read and to search than one line for each file
- An eleventh check that always passes: A check that cannot fail reads as a guard and is none, and the count of checks would change

---

### Where do the tests of the size line go?

> The command line of the tree check, run on a copy of the tree: it catches a line for a file over the figure, no line for a file at or under it, a front matter that is not counted and an exit code that stays; it misses whether 20,000 characters is near 5k tokens

**Why:** The repo tests the tree check at this one seam. Source: the existing tests of the tree check.

---

### Where do the tests of the new file of the idea folder go?

> The command line of the tree check, run on a copy of the tree that holds skills/idea/REFINE.md: it catches a failure on that file; it misses what the file says

**Why:** The repo tests the tree check at this one seam. Source: the test of SECTIONS.md.

---

### Where do the tests of the text of the owner-gate skill go?

> Not proven by a test: the rule of the repo bars a test of prose; the tree check still fails on a link that does not resolve

**Why:** The requirement The suite holds no word test settles it.

---

### Where do the tests of the text of the idea command go?

> Not proven by a test: the rule of the repo bars a test of prose; the tree check still fails on a link that does not resolve

**Why:** The requirement The suite holds no word test settles it.

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| What does a reader of the tree check's output see in a size line? | The word NOTE, the word size, the path of the file as the tree shows it, the count of characters of its body and the figure, as in: NOTE size skills/ship/SKILL.md 22740 characters, over 20000 | agent |
| Where does the figure of 20,000 characters live? | A named constant in the tree check | agent |
| Which file of the owner-gate skill holds the section Push and draft? | PLAN-GATE.md, the file of the plan gate | agent |
| How do other files point at a section that moved? | By the file and the skill: the name of the section, then the reference file, then the skill, and a link of a document names the new file and its heading | agent |
| Which test files hold the new tests? | A new file, maintainer/test_tree_check_size.py, for the size line, and the test of REFINE.md beside the test of SECTIONS.md in maintainer/test_idea_skill.py | agent |

### What does a reader of the tree check's output see in a size line?

> The word NOTE, the word size, the path of the file as the tree shows it, the count of characters of its body and the figure, as in: NOTE size skills/ship/SKILL.md 22740 characters, over 20000

**Why:** The line states what the script measured. My judgement, not researched.

**Not chosen:**

- The same line with a count of tokens, the characters divided by 4: A number named tokens that is no count of tokens would mislead its reader

---

### Where does the figure of 20,000 characters live?

> A named constant in the tree check

**Why:** Only this repo runs the tree check, so its figure is no choice of a project. Source: the folder maintainer, which the plugin does not use at run time.

**Not chosen:**

- A key of i2c.yaml: A key of i2c.yaml is a public contract of the plugin and raises the version of the config, and the tree check is a tool of this repo only

---

### Which file of the owner-gate skill holds the section Push and draft?

> PLAN-GATE.md, the file of the plan gate

**Why:** By the aim, a part that only the plan gate needs goes to the file of the plan gate. Source: the section itself, which starts when the plan gate has its outcome.

**Not chosen:**

- SKILL.md, where it stands today: Only a session at the plan gate pushes and opens the draft, so every other load of the skill would read rules that it never uses

---

### How do other files point at a section that moved?

> By the file and the skill: the name of the section, then the reference file, then the skill, and a link of a document names the new file and its heading

**Why:** The repo already names a reference file in this way, as in the AUTONOMY.md of the grilling skill. Source: the pointers of the existing skills.

**Not chosen:**

- By the skill alone, as today: A session would open SKILL.md, not find the section there and have to search for it

---

### Which test files hold the new tests?

> A new file, maintainer/test_tree_check_size.py, for the size line, and the test of REFINE.md beside the test of SECTIONS.md in maintainer/test_idea_skill.py

**Why:** It follows the layout that the tests of the tree check already have. Source: the test files of the tree check under maintainer.

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Four slices: the size line of the tree check; the tree check takes REFINE.md as a file of the idea folder; the rules of a refine move to REFINE.md; the owner-gate skill gets a file for each gate | agent |

### How is the change cut into slices?

> Four slices: the size line of the tree check; the tree check takes REFINE.md as a file of the idea folder; the rules of a refine move to REFINE.md; the owner-gate skill gets a file for each gate

**Why:** The first slice is the size line: it is the one slice with new behaviour, and it crosses the only layer of code that the change touches. The two moves of text change no behaviour, as a refactor does, so no slice runs through them as a tracer bullet. Source: the cut rules of the grilling skill.

**Not chosen:**

- Two slices: all the code, then all the text: One slice of text would move two skills at once, and a fault in one move would hold up the other
