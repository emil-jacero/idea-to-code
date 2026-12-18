# Decisions

The context tool printed this file from the log. Do not edit it: the next print writes it again.

## Least confident

### Which parts of the idea command does a run not always need?

> Only the rules of a refine, the section A written change

**Doubt:** A repo with a tracker or a store reads the paragraph on the track in every run, and a later count may show that the two small parts were worth a file of their own.

### What does the size line measure?

> The characters of the body, with 20,000 as the figure

**Doubt:** Skill text with many paths and code spans may hold more than one token for 4 characters, so a body of 20,000 characters may be well over 5k tokens.

### Which file of the owner-gate skill holds the section Push and draft?

> PLAN-GATE.md, the file of the plan gate

**Doubt:** One missed pointer to Push and draft sends a session to a file that no longer holds the section, and no test finds a pointer that is written in words.

### Which parts of the slice-build skill does a run not always need?

> Before the first slice and After the last slice, each in a file of its own

**Doubt:** A build that resumes in a new session may skip Before the first slice if the pointer does not say when to read it.

### Which part of the setup skill does a run not always need?

> The path of a workspace, in a file of its own

**Doubt:** The new file shares the name WORKSPACE.md with a file of the grilling skill; a reader may confuse the two.

### Which part of the ship command does a run not always need?

> What follows a tool answer other than clean, green or none: the conflict, red, running and exit 2 roads, and After the archive commit

**Doubt:** The requirement that the folder of the ship command holds SKILL.md and no other file changes; the reason for that rule may be one I have not found.

### What are the new files of the three skills named?

> slice-build/BEFORE-FIRST-SLICE.md, slice-build/AFTER-LAST-SLICE.md, setup/WORKSPACE.md, ship/FAILURES.md

**Doubt:** Two files named WORKSPACE.md in two skills.

### How is the refined change cut into slices?

> Seven slices: the four of the plan, S2 widened to the ship folder, and one slice each for slice-build, setup and ship

**Doubt:** Seven slices of moved text make the final review long.

### How is the owner-gate skill divided into files?

> SKILL.md keeps what every load needs, and one file for each gate holds the whole procedure of that gate, from the check of its criteria to the owner's answer

**Doubt:** The text after the context system still mixes the steps of both gates in Apply a gate, read on the default branch at e41b35a; a step that serves both gates may be written twice or split with a pointer.

### What does check 8 of the tree check require of the slice-build skill once its start and end move out?

> Check 8 requires the files BEFORE-FIRST-SLICE.md and AFTER-LAST-SLICE.md in place of the two moved headings, and keeps the heading After verify

**Doubt:** No test covers the new file list of check 8; the check command on the repo tree is its only proof.

### How does the fix round keep the rule of the report commit when After the last slice moves out of SKILL.md?

> Step 7 of FIX-ROUND.md states the rule itself: commit build-report.md and findings.yaml alone, and on a failed check command follow A failed check at the report commit in CHECKS.md

**Doubt:** A reader may hold the old FIX-ROUND.md line, which named After the last slice as part of the fix round, as a rule that the fix round runs the whole end of a build.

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
| Does the refine also take the setup and ship skills? | Take both into this change | owner |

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

**Why:** Each load of the skill is for one gate or for a check, never for both gates. Source: the description line of the skill, which names the four points. Recommended: The rules of one gate: a session at the plan gate does not need the rules of the result gate, a session at the result gate does not need those of the plan gate, and the two checks before a build and before a push need neither

**Not chosen:**

- Also the record of a gate, which is written only when a gate ends: Both gates end with the record, and the push check reads it, so every load of the skill needs it

---

### Which parts of the idea command does a run not always need?

> Only the rules of a refine, the section A written change

**Why:** The refine section is the one large part that most runs of the Idea phase never use. Source: the route table of the command, which sends only the name of a written change there. Recommended: Only the rules of a refine, the section A written change

**Not chosen:**

- Also the design-question step and the paragraph on the track: Each holds about 1,000 characters, and a file of its own costs a pointer and one more read for a saving of about 250 tokens
- Also the section Start the run: Every new run and every resume needs it, and only a refine does not

---

### What does the size line measure?

> The characters of the body, with 20,000 as the figure

**Why:** A count of characters needs no library and is the same on every machine. It stands for 5k tokens at 4 characters a token, which is an assumption of the plan: the documentation gives no rate. Recommended: The characters of the body, with 20,000 as the figure

**Not chosen:**

- The words of the body, with 3,700 as the figure: Skill text is full of paths and code spans, which a count of words reads as one word each
- The tokens of the body, counted with a tokenizer library: A new library is a new dependency, and a rule of thumb needs no exact count

---

### Which files does the size line cover?

> Each SKILL.md under skills/, its body without the front matter

**Why:** The figure of the documentation is for the body of SKILL.md only. Source: the evidence note on the size guidance. Recommended: Each SKILL.md under skills/, its body without the front matter

**Not chosen:**

- Also each reference file: The documentation sets no limit for a reference file, which costs nothing until it is read

---

### Does the refine also take the setup and ship skills?

> Take both into this change

**Why:** I thought we were optimizing all skills

**Not chosen:**

- Leave them out, a later change: Setup has room for about 1,000 bytes

### Critical behaviours

No behaviour of this change is marked as critical.

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Where do the rules of a refine go? | A new file REFINE.md beside SKILL.md, linked from the route table of SKILL.md | agent |
| In which form does the tree check print the sizes? | One line for each file over the figure, starting with NOTE, after the lines of the checks and before the summary line; it is no check, and the exit code and the summary do not count it | agent |
| Where do the tests of the size line go? | The command line of the tree check, run on a copy of the tree: it catches a line for a file over the figure, no line for a file at or under it, a front matter that is not counted and an exit code that stays; it misses whether 20,000 characters is near 5k tokens | agent |
| Where do the tests of the new file of the idea folder go? | The command line of the tree check, run on a copy of the tree that holds skills/idea/REFINE.md: it catches a failure on that file; it misses what the file says | agent |
| Where do the tests of the text of the owner-gate skill go? | Not proven by a test: the rule of the repo bars a test of prose; the tree check still fails on a link that does not resolve | rule |
| Where do the tests of the text of the idea command go? | Not proven by a test: the rule of the repo bars a test of prose; the tree check still fails on a link that does not resolve | rule |
| Which parts of the slice-build skill does a run not always need? | Before the first slice and After the last slice, each in a file of its own | agent |
| Which part of the setup skill does a run not always need? | The path of a workspace, in a file of its own | agent |
| Which part of the ship command does a run not always need? | What follows a tool answer other than clean, green or none: the conflict, red, running and exit 2 roads, and After the archive commit | agent |
| How is the owner-gate skill divided into files? | SKILL.md keeps what every load needs, and one file for each gate holds the whole procedure of that gate, from the check of its criteria to the owner's answer | agent |
| How do the two context-skills requirements follow the move? | Modify the two requirements to read the new files | owner |

### Where do the rules of a refine go?

> A new file REFINE.md beside SKILL.md, linked from the route table of SKILL.md

**Why:** Only a file that no other route reads saves the tokens. Source: the list of allowed files in the tree check. Recommended: A new file REFINE.md beside SKILL.md, linked from the route table of SKILL.md

**Not chosen:**

- Into WRITE.md, which holds the write stage: Every run of the Idea phase reads WRITE.md, so the rules of a refine would still load in every run

---

### In which form does the tree check print the sizes?

> One line for each file over the figure, starting with NOTE, after the lines of the checks and before the summary line; it is no check, and the exit code and the summary do not count it

**Why:** The owner's answer is that the check prints each size and fails nothing. A line of its own kind keeps the lines of the checks as they are. Source: the main function of the tree check. Recommended: One line for each file over the figure, starting with NOTE, after the lines of the checks and before the summary line; it is no check, and the exit code and the summary do not count it

**Not chosen:**

- One line that lists every file over the figure: One long line is harder to read and to search than one line for each file
- An eleventh check that always passes: A check that cannot fail reads as a guard and is none, and the count of checks would change

---

### Where do the tests of the size line go?

> The command line of the tree check, run on a copy of the tree: it catches a line for a file over the figure, no line for a file at or under it, a front matter that is not counted and an exit code that stays; it misses whether 20,000 characters is near 5k tokens

**Why:** The repo tests the tree check at this one seam. Source: the existing tests of the tree check. Recommended: The command line of the tree check, run on a copy of the tree: it catches a line for a file over the figure, no line for a file at or under it, a front matter that is not counted and an exit code that stays; it misses whether 20,000 characters is near 5k tokens

---

### Where do the tests of the new file of the idea folder go?

> The command line of the tree check, run on a copy of the tree that holds skills/idea/REFINE.md: it catches a failure on that file; it misses what the file says

**Why:** The repo tests the tree check at this one seam. Source: the test of SECTIONS.md. Recommended: The command line of the tree check, run on a copy of the tree that holds skills/idea/REFINE.md: it catches a failure on that file; it misses what the file says

---

### Where do the tests of the text of the owner-gate skill go?

> Not proven by a test: the rule of the repo bars a test of prose; the tree check still fails on a link that does not resolve

**Why:** The requirement The suite holds no word test settles it. Recommended: Not proven by a test: the rule of the repo bars a test of prose; the tree check still fails on a link that does not resolve

---

### Where do the tests of the text of the idea command go?

> Not proven by a test: the rule of the repo bars a test of prose; the tree check still fails on a link that does not resolve

**Why:** The requirement The suite holds no word test settles it. Recommended: Not proven by a test: the rule of the repo bars a test of prose; the tree check still fails on a link that does not resolve

---

### Which parts of the slice-build skill does a run not always need?

> Before the first slice and After the last slice, each in a file of its own

**Why:** Verify and Ship load the skill only for its fix round, and the write stage only for the form of the input; none of them runs the start or the end of a build, and the build command already names After the last slice as a step of its own. Moving both takes the body from 23,925 to about 16,200 characters. Source: the mentions of the skill in skills/build, skills/verify and skills/ship.

**Not chosen:**

- Only After the last slice: The body stays at about 20,200 characters, over the figure
- The steps of a slice, (a) to (g): Every build needs them at every slice, so a build saves nothing

---

### Which part of the setup skill does a run not always need?

> The path of a workspace, in a file of its own

**Why:** Only a folder that is a workspace takes that path, and The kind of the folder already decides it before any step. Moving it takes the body from 22,983 to about 19,300 characters. Source: the section The kind of the folder of skills/setup/SKILL.md.

**Not chosen:**

- The migration: Its 2,000 characters leave the body over the figure; and MIGRATE.md is read by check h

---

### Which part of the ship command does a run not always need?

> What follows a tool answer other than clean, green or none: the conflict, red, running and exit 2 roads, and After the archive commit

**Why:** A run whose merge test is clean and whose checks are green never reads those roads, and each road starts at one answer of a tool, so the condition of the read is plain. Moving them takes the body from 22,274 to about 16,000 characters. Source: the stages Push and checks and Archive of skills/ship/SKILL.md.

**Not chosen:**

- The resume of a final review that waits: Its rules are woven through the start and items 3 to 6 of Final review, so the cut leaves pointers in many places

---

### How is the owner-gate skill divided into files?

> SKILL.md keeps what every load needs, and one file for each gate holds the whole procedure of that gate, from the check of its criteria to the owner's answer

**Why:** A session at a gate then reads SKILL.md and one more file, each from top to bottom. The documentation advises one level of reference files, linked from SKILL.md. Source: the evidence note on the size guidance. Recommended: SKILL.md keeps what every load needs, and one file for each gate holds the whole procedure of that gate, from the check of its criteria to the owner's answer

**Not chosen:**

- SKILL.md keeps the numbered steps, and each step points into a file of the gate for its own sentences: A session would jump between two files inside one numbered procedure, and could miss a step
- One reference file holds the details of both gates: A session at one gate would still read the rules of the other gate, which is what the split is to save

---

### How do the two context-skills requirements follow the move?

> Modify the two requirements to read the new files

**Why:** 

**Not chosen:**

- Keep those rules in SKILL.md: Splits the procedure of the plan gate and the start of a build between two files, against the decisions of the plan

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| What does a reader of the tree check's output see in a size line? | The word NOTE, the word size, the path of the file as the tree shows it, the count of characters of its body and the figure, as in: NOTE size skills/ship/SKILL.md 22740 characters, over 20000 | agent |
| Where does the figure of 20,000 characters live? | A named constant in the tree check | agent |
| Which file of the owner-gate skill holds the section Push and draft? | PLAN-GATE.md, the file of the plan gate | agent |
| How do other files point at a section that moved? | By the file and the skill: the name of the section, then the reference file, then the skill, and a link of a document names the new file and its heading | agent |
| Which test files hold the new tests? | A new file, maintainer/test_tree_check_size.py, for the size line, and the test of REFINE.md beside the test of SECTIONS.md in maintainer/test_idea_skill.py | agent |
| What are the new files of the three skills named? | slice-build/BEFORE-FIRST-SLICE.md, slice-build/AFTER-LAST-SLICE.md, setup/WORKSPACE.md, ship/FAILURES.md | agent |
| Where do the tests of the failures file of the ship folder go? | maintainer/test_tree_check_ship.py, beside the tests of the ship folder | agent |

### What does a reader of the tree check's output see in a size line?

> The word NOTE, the word size, the path of the file as the tree shows it, the count of characters of its body and the figure, as in: NOTE size skills/ship/SKILL.md 22740 characters, over 20000

**Why:** The line states what the script measured. My judgement, not researched. Recommended: The word NOTE, the word size, the path of the file as the tree shows it, the count of characters of its body and the figure, as in: NOTE size skills/ship/SKILL.md 22740 characters, over 20000

**Not chosen:**

- The same line with a count of tokens, the characters divided by 4: A number named tokens that is no count of tokens would mislead its reader

---

### Where does the figure of 20,000 characters live?

> A named constant in the tree check

**Why:** Only this repo runs the tree check, so its figure is no choice of a project. Source: the folder maintainer, which the plugin does not use at run time. Recommended: A named constant in the tree check

**Not chosen:**

- A key of i2c.yaml: A key of i2c.yaml is a public contract of the plugin and raises the version of the config, and the tree check is a tool of this repo only

---

### Which file of the owner-gate skill holds the section Push and draft?

> PLAN-GATE.md, the file of the plan gate

**Why:** By the aim, a part that only the plan gate needs goes to the file of the plan gate. Source: the section itself, which starts when the plan gate has its outcome. Recommended: PLAN-GATE.md, the file of the plan gate

**Not chosen:**

- SKILL.md, where it stands today: Only a session at the plan gate pushes and opens the draft, so every other load of the skill would read rules that it never uses

---

### How do other files point at a section that moved?

> By the file and the skill: the name of the section, then the reference file, then the skill, and a link of a document names the new file and its heading

**Why:** The repo already names a reference file in this way, as in the AUTONOMY.md of the grilling skill. Source: the pointers of the existing skills. Recommended: By the file and the skill: the name of the section, then the reference file, then the skill, and a link of a document names the new file and its heading

**Not chosen:**

- By the skill alone, as today: A session would open SKILL.md, not find the section there and have to search for it

---

### Which test files hold the new tests?

> A new file, maintainer/test_tree_check_size.py, for the size line, and the test of REFINE.md beside the test of SECTIONS.md in maintainer/test_idea_skill.py

**Why:** It follows the layout that the tests of the tree check already have. Source: the test files of the tree check under maintainer. Recommended: A new file, maintainer/test_tree_check_size.py, for the size line, and the test of REFINE.md beside the test of SECTIONS.md in maintainer/test_idea_skill.py

---

### What are the new files of the three skills named?

> slice-build/BEFORE-FIRST-SLICE.md, slice-build/AFTER-LAST-SLICE.md, setup/WORKSPACE.md, ship/FAILURES.md

**Why:** Each name repeats the heading that the build command and the reference documents already point at, and FAILURES.md matches the file of the same role in the slice-build skill. My judgement, not researched.

**Not chosen:**

- Short names: slice-build/START.md, slice-build/END.md, setup/WORKSPACE-PATH.md, ship/ROADS.md: The names do not match the headings that other files point at

---

### Where do the tests of the failures file of the ship folder go?

> maintainer/test_tree_check_ship.py, beside the tests of the ship folder

**Why:** The tests of the folder of the ship command already stand there. Source: the May affect line of S1.

**Not chosen:**

- maintainer/test_idea_skill.py, beside the test of REFINE.md: That file is about the idea folder

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Four slices: the size line of the tree check; the tree check takes REFINE.md as a file of the idea folder; the rules of a refine move to REFINE.md; the owner-gate skill gets a file for each gate | agent |
| How is the refined change cut into slices? | Seven slices: the four of the plan, S2 widened to the ship folder, and one slice each for slice-build, setup and ship | agent |
| What does check 8 of the tree check require of the slice-build skill once its start and end move out? | Check 8 requires the files BEFORE-FIRST-SLICE.md and AFTER-LAST-SLICE.md in place of the two moved headings, and keeps the heading After verify | agent |
| How does the fix round keep the rule of the report commit when After the last slice moves out of SKILL.md? | Step 7 of FIX-ROUND.md states the rule itself: commit build-report.md and findings.yaml alone, and on a failed check command follow A failed check at the report commit in CHECKS.md | agent |

### How is the change cut into slices?

> Four slices: the size line of the tree check; the tree check takes REFINE.md as a file of the idea folder; the rules of a refine move to REFINE.md; the owner-gate skill gets a file for each gate

**Why:** The first slice is the size line: it is the one slice with new behaviour, and it crosses the only layer of code that the change touches. The two moves of text change no behaviour, as a refactor does, so no slice runs through them as a tracer bullet. Source: the cut rules of the grilling skill. Recommended: Four slices: the size line of the tree check; the tree check takes REFINE.md as a file of the idea folder; the rules of a refine move to REFINE.md; the owner-gate skill gets a file for each gate

**Not chosen:**

- Two slices: all the code, then all the text: One slice of text would move two skills at once, and a fault in one move would hold up the other

---

### How is the refined change cut into slices?

> Seven slices: the four of the plan, S2 widened to the ship folder, and one slice each for slice-build, setup and ship

**Why:** The owner took setup and ship into this change. Each move of text is a slice of its own, so a pointer that one move misses is found in its own slice. The three new slices depend on S1, so their Done when can read the size line; S7 depends on S2.

**Not chosen:**

- Two changes: this one as planned, and a second for the three new skills: Two plan gates, two verify runs and two pull requests for one kind of move

---

### What does check 8 of the tree check require of the slice-build skill once its start and end move out?

> Check 8 requires the files BEFORE-FIRST-SLICE.md and AFTER-LAST-SLICE.md in place of the two moved headings, and keeps the heading After verify

**Why:** Check 8 guards what another file names. After the move, the build command and the reference docs name the two files, not the headings, and check c already resolves each link anchor. The change stays inside the requirement The tree check keeps only checks that a tool, a link or a leak guard relies on.

**Not chosen:**

- SKILL.md keeps the headings Before the first slice and After the last slice as pointer sections: The Done when line of S5 says SKILL.md holds neither heading
- Stop the build for a refine that adds the check to a slice: No requirement changes: the tree-check requirement already asks that a file another file names exists, so the plan needs no new gate

---

### How does the fix round keep the rule of the report commit when After the last slice moves out of SKILL.md?

> Step 7 of FIX-ROUND.md states the rule itself: commit build-report.md and findings.yaml alone, and on a failed check command follow A failed check at the report commit in CHECKS.md

**Why:** The fix round took only this rule from After the last slice; stating it keeps the scenario A fix round reads neither. The runner line and the tests-commit sentence of SKILL.md also say their facts without pointing at BEFORE-FIRST-SLICE.md.

**Not chosen:**

- Step 7 links AFTER-LAST-SLICE.md for the rule: The scenario A fix round reads neither says that no sentence on the way of a fix round sends the session to AFTER-LAST-SLICE.md
