# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### How does the Evidence field mark a file that the test writer may read?

> The words outside tool in the few words of that file, in the same field

**Doubt:** A session may leave out the words outside tool, and then the test writer gets no file on the tool and guesses the shape of its answer.

### How is the change cut into slices?

> Five slices: S1 the unknowns; S2 the sixth field in both OpenSpec configs with version 3 of setup; S3 the field in the write stage and the build; S4 the check of a research note; S5 the evidence in the briefs

**Doubt:** S1 only touches the Idea texts and crosses no layer of the build, so the first slice is no true tracer bullet of the whole change.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| How far do explore and propose go to settle an assumption or an unclear topic? | They research every assumption and every unclear topic, and run an experiment where one can run and the answer is not clear | owner |
| Does research also start when nothing looks unclear? | On a trigger, and the session must look for triggers: the first answer of explore holds an Unknowns list beside the Checked claims list, and each line of it gets a read, a research run or a check | owner |
| How much goes into this change? | Both halves in one change: the research rule of explore and propose, and the briefs of the build that name the evidence to the writers | owner |
| Does the side-steps switch still stop every research run and every prototype when it is off? | Yes: with the switch off, no side step starts, and each unknown that reading cannot settle goes to the owner as a question | rule |
| What happens to a line of the list of unknowns that no reading and no side step can settle? | It stays an open claim, and the grill asks the owner | rule |
| What may the code writer take from the evidence that its brief names? | Facts and exact values, such as a version, a hash or the shape of an answer of a tool; no code of a prototype or of a check script | agent |
| Do the docs writer and the sub-agent that runs verify get the evidence? | No: neither brief names the evidence | agent |
| May the test writer read the evidence? | Only for facts on outside tools: its brief names the evidence files that show how a library or a tool behaves, and every expected value of the product still comes from the spec | owner |
| Does the code review get the evidence? | No: the code review stays as it is, with no evidence | owner |
| When does the research on one unknown stop? | A test per line: a line is settled when the session can state the claim with a source; when the sources conflict, one more pass, and then the line stays open and the grill asks you | owner |
| Who checks a research note before a writer reads it? | A fresh sub-agent: before propose names a note to a writer, a sub-agent opens the sources of the claims that the plan rests on, and marks each as confirmed or not | owner |
| What happens to a claim that the check of a research note does not confirm? | The claim goes back to open: one more research pass, and when that does not settle it, the grill asks the owner; no brief names the note for that claim before it is settled | agent |
| Which evidence files does the check cover? | Research notes only | agent |
| When does the check of a research note run? | In the write stage, before the design names the note in an Evidence field | agent |
| Does a decided small change, whose grill asks no question, write the list of unknowns too? | Yes: every run of the Idea phase writes the list in its first answer, also a decided small change | rule |
| Does the folder of a library check reach the writers of the build? | No: the Evidence field never names a library check, and the check of a research note does not run on it; the writers get the version of the library from the Libraries section of the design, which both briefs already pass on | owner |

### How far do explore and propose go to settle an assumption or an unclear topic?

> They research every assumption and every unclear topic, and run an experiment where one can run and the answer is not clear

**Why:** I have seen greater success with swarms when the context is sharable. If we were to modify the explore and propose skill to always research and try and experiment more often, we gather and produce context that would be relevant to any subagent, thus improving their quality.

**Not chosen:**

- They settle only the facts that the design rests on, as today

---

### Does research also start when nothing looks unclear?

> On a trigger, and the session must look for triggers: the first answer of explore holds an Unknowns list beside the Checked claims list, and each line of it gets a read, a research run or a check

**Why:** recommendation: A reacts only to what the session notices, and a session does not notice what it does not know. B pays for a research run on every idea, also where it changes no decision: the grill's rule against padding speaks against that (skills/grilling/SKILL.md:108), and every line of context costs tokens in each sub-agent that reads it (field research of the front-desk run, orchestration-field.md:156). C makes the search for unclear topics a list that the owner sees and a check can find. My judgement on the choice among the three, not researched.

**Not chosen:**

- Only on a trigger: a written assumption, or a topic that the session cannot state a claim about. An explore that reads the code and finds nothing open starts no research run
- Always: every explore starts one research run on the topic of the idea before its first question, also when nothing looks unclear

---

### How much goes into this change?

> Both halves in one change: the research rule of explore and propose, and the briefs of the build that name the evidence to the writers

**Why:** recommendation: The count of past builds shows that the evidence does not reach a writer unless the brief names it: 3 of 167 read it where the brief named nothing, 28 of 39 where it named a file (evidence/01-evidence-reads-by-subagents). So the research rule alone does not give the benefit that the owner named. The form of the evidence and the rules for its readers also depend on each other: the same count shows writers copying values and code from evidence. The two halves change different files and stay small. My judgement on the size, not researched.

**Not chosen:**

- The research rule only. The briefs of the build stay as they are, and a later change makes the evidence reach the writers
- Both halves, as two changes: the research rule is proposed and built first, and the briefs follow as a second change with its own explore

---

### Does the side-steps switch still stop every research run and every prototype when it is off?

> Yes: with the switch off, no side step starts, and each unknown that reading cannot settle goes to the owner as a question

**Why:** The grill's rule on side steps says so (skills/grilling/SKILL.md:21), and the config lists the three skills that read the switch (skills/setup/CONFIG.md:24). The wider rule changes when a side step starts, not whether the switch holds.

---

### What happens to a line of the list of unknowns that no reading and no side step can settle?

> It stays an open claim, and the grill asks the owner

**Why:** Step 3 of explore says that a claim that stays open and that the design rests on is an assumption, and that the grill asks it (skills/explore/SKILL.md:33).

---

### What may the code writer take from the evidence that its brief names?

> Facts and exact values, such as a version, a hash or the shape of an answer of a tool; no code of a prototype or of a check script

**Why:** The owner settled that the briefs of the build name the evidence to the writers. The prototype skill says: capture the answer, never fold the code (skills/prototype/SKILL.md:39). In past builds, 8 of 18 code writers that read evidence took code or values from it (evidence/01-evidence-reads-by-subagents, section 5). Sources say that the code writer gains from exact facts that its edit depends on (evidence/02-context-volume-and-agent-quality, section 5.3).

**Not chosen:**

- Anything: the brief names the files and sets no limit

---

### Do the docs writer and the sub-agent that runs verify get the evidence?

> No: neither brief names the evidence

**Why:** The brief of the verify sub-agent names the change, the working branch and the verify command, and nothing of the build (skills/grilling/AUTONOMY.md:37), and a verifier needs criteria, not the story of the design (evidence/02-context-volume-and-agent-quality, section 5.5). The docs writer works from the diff. No finding shows that either lacks a fact, and each line of a brief costs tokens in its reader (docs/research/chief-of-staff/orchestration-field.md:156). My judgement on the docs writer, not researched.

**Not chosen:**

- Yes: both briefs name it

---

### May the test writer read the evidence?

> Only for facts on outside tools: its brief names the evidence files that show how a library or a tool behaves, and every expected value of the product still comes from the spec

**Why:** recommendation: A sub-agent that lacks a fact invents one, and one test writer of the past builds built an error value from what a check showed of a library: that use is worth keeping. An expected value of the product taken from a note breaks the written rule of the test-writer brief (skills/slice-build/BRIEFS.md:30). Sources: the scan of past builds (evidence/01-evidence-reads-by-subagents, section 5) and the source note (evidence/02-context-volume-and-agent-quality, sections 2.4 and 5.2). The choice among the three is my judgement.

**Not chosen:**

- No: the test writer gets the spec only, and propose writes each fact that a test needs into the spec or the design: A fact on an outside tool, such as the shape of an error that a library returns, is copied into the plan by hand, and the copy can differ from what the check showed
- Yes, with no limit: its brief names every evidence file that the slice rests on: It gives up the rule that expected values come from the spec; tests written from an implementation found fewer faults in two studies (read as abstracts)

---

### Does the code review get the evidence?

> No: the code review stays as it is, with no evidence

**Why:** recommendation: The review skill says that the diff is read without the context that wrote it (skills/code-review/SKILL.md:6), and Cognition and Anthropic both report that a fresh reviewer finds more (evidence/02-context-volume-and-agent-quality, section 5.1). No source measured research notes given to a reviewer: that part is not settled.

**Not chosen:**

- Yes: the prompt of the code review names the evidence files of the change: The notes argue for the chosen design, and framing moved the verdict of review models in one study (read as an abstract)

---

### When does the research on one unknown stop?

> A test per line: a line is settled when the session can state the claim with a source; when the sources conflict, one more pass, and then the line stays open and the grill asks you

**Why:** recommendation: OpenAI's guide stops research when the agent can name the exact content to change, and escalates once when signals conflict; that maps onto a claim with a source. The one stop rule with a measurement is a turn cap for whole runs, not for research (evidence/02-context-volume-and-agent-quality, section 4). My judgement on the choice.

**Not chosen:**

- A budget per research run: its brief gives a limit of tool calls by the size of the question, such as 5, 10 or 15: The numbers are a guess for this flow, and Anthropic reports that removing a large budget lowered cost at equal performance
- No stop rule: each research run ends when its agent judges the question answered, as today: With research on every unknown, nothing bounds the time and the tokens of an explore

---

### Who checks a research note before a writer reads it?

> A fresh sub-agent: before propose names a note to a writer, a sub-agent opens the sources of the claims that the plan rests on, and marks each as confirmed or not

**Why:** recommendation: The sources point to a check of the research, not to its volume (evidence/02-context-volume-and-agent-quality, sections 2.3 and 3.2), and a checker that neither wrote nor ordered the work is the form that the flow already uses for the code review. No source measured a sub-agent check of research notes: my judgement.

**Not chosen:**

- The session: it opens the source of each claim that the plan rests on before it writes the finding into the ledger: The session asked the question and wants the answer, so it is the weakest checker of it
- You: the plan gate lists each note that a brief names, and you read them before the build: More reading for you at each plan gate, and a run at the autonomy run waits on it
- Nobody: a note is used as written, as today: A wrong line in a note reaches every writer whose brief names it

---

### What happens to a claim that the check of a research note does not confirm?

> The claim goes back to open: one more research pass, and when that does not settle it, the grill asks the owner; no brief names the note for that claim before it is settled

**Why:** It is the stop test that the owner settled for one unknown, applied to a claim that lost its source. Propose already writes a new entry when a finding contradicts what a settled entry rests on (skills/propose/SKILL.md:35).

**Not chosen:**

- The claim stays as the note wrote it, with the result of the check beside it

---

### Which evidence files does the check cover?

> Research notes only

**Why:** The files of a prototype or of a runnable check hold the command and its output, so a reader can run them again. A research note holds sentences of an agent about sources, and unchecked files of that kind scored below no files (evidence/02-context-volume-and-agent-quality).

**Not chosen:**

- Every evidence file, also the files of a prototype and of a runnable check

---

### When does the check of a research note run?

> In the write stage, before the design names the note in an Evidence field

**Why:** Only a note that a slice rests on reaches a writer, so only such a note costs a large sub-agent. A note that only answered a grill question is read by the session and the owner, not by a writer.

**Not chosen:**

- At once when each research run reports, in the grill

---

### Does a decided small change, whose grill asks no question, write the list of unknowns too?

> Yes: every run of the Idea phase writes the list in its first answer, also a decided small change

**Why:** The merged Idea phase has no fast path: a decided small change gets the same grill with no question, and the session still looks up the facts and writes the claims. The list belongs to that lookup.

**Not chosen:**

- No: only a run whose grill asks a question writes the list

---

### Does the folder of a library check reach the writers of the build?

> No: the Evidence field never names a library check, and the check of a research note does not run on it; the writers get the version of the library from the Libraries section of the design, which both briefs already pass on

**Why:** recommendation: The one exact value a writer needs from a library check is its version, and the Libraries section of the design holds it (skills/idea/SECTIONS.md:40), which both writers get through contextFiles (skills/slice-build/BRIEFS.md:16). How a library behaves at run time is settled by a runnable check, which this plan already passes to the test writer. The source note: evidence/02-context-volume-and-agent-quality. My judgement on the sheet.

**Not chosen:**

- The code writer only: a slice that uses the library names its sheet in its Evidence field, and the code writer takes the version and other exact values from it; no check of a research note on it, because a script fetched the facts: The sheet is mostly health facts and flags that no code needs, and the source note found that volume beyond the facts a writer depends on lowers quality
- Both writers: as b, and the sheet also carries the words outside tool, so the test writer gets it for the stand-ins of that library: As b, and the sheet shows nothing of how the library behaves, so it gives a stand-in no shape; a runnable check marked outside tool does that already

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| The third step changes only the line of the version | lost-data | The step rewrites the i2c.yaml of each repo that runs setup, and a wrong step drops a key, a value or a comment of that file. | agent |
| The build reads a plan from before the field | public-contract | Parked plans in repos that are set up hold slice blocks of five fields, and a build that refused them would stop each of those changes. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Where is the Unknowns list stored? | As open claims in the ledger: each unknown is written as a claim with the mark open, worded as the guess of the session, before it is settled. Example: the claim "No released config holds the old key", open, then true or false with its source | owner |
| Where does the plan say which evidence file a slice rests on, now that a slice block has five fields? | A sixth field of the slice: an Evidence line, the last line of the slice block after Done when, which the write stage writes and the build copies into the briefs | owner |
| Seam of the rule of the unknowns: where do its tests go? | The text of the skill files: unit tests under maintainer/ read skills/grilling/UNKNOWNS.md and the three texts that point at it, and look for the sentence of each rule | agent |
| Seam of the Evidence field: where do its tests go? | The text of the files: unit tests under maintainer/ read both OpenSpec configs, the write stage and the input of the build | agent |
| Seam of the check of a research note: where do its tests go? | The text of the files: unit tests under maintainer/ read the research skill, the write stage and the table of the models | agent |
| Seam of the evidence in the briefs: where do its tests go? | The text of the files: unit tests under maintainer/ read the briefs, the input of the build, the code review and the rule on the verify sub-agent | agent |
| Seam of what a real session does with the new text: where is it proven? | Not proven by a test: one live check by hand at verify, in a scratch repo, reads the first answer, the ledger, the slice block and the two briefs | agent |
| Does the sixth field raise the version of i2c.yaml? | Yes: version 3, with a step of the migration program that changes only the line of the version, a section of the migration guide that names the two changed rules of the example OpenSpec config, and a record under maintainer/fixtures/setup-version/3/ | rule |
| Seam of the version 3 of setup: where do its tests go? | The command lines of the migration program and of the check script, run as commands on example files by tests under maintainer/, and the record test of the version, which reads the four places of the version and the hashes of the copied files | agent |

### Where is the Unknowns list stored?

> As open claims in the ledger: each unknown is written as a claim with the mark open, worded as the guess of the session, before it is settled. Example: the claim "No released config holds the old key", open, then true or false with its source

**Why:** recommendation: The ledger already holds claims with the mark open, and the tool already updates a mark and checks a claim again when its source file changed (skills/grilling/LEDGER.md:52, skills/ledger/SKILL.md:46). So A needs no change to the ledger tool, which merged today and whose spec is not archived yet. A guess written before the lookup follows the same rule as the predictions of a question, and the repo's own research note on method asks for it (docs/research/scientific-method-in-software-engineering.md:147). B fits a pure topic question better but changes the tool and its form. C leaves no trace of an unknown that is never settled. My judgement on the choice, not researched.

**Not chosen:**

- As a list of its own in the ledger: a new part named unknowns, each line with a question, a status, an answer and a source
- In the chat only: the list stands in the first answer, and only what gets settled is written to the ledger, as a claim

---

### Where does the plan say which evidence file a slice rests on, now that a slice block has five fields?

> A sixth field of the slice: an Evidence line, the last line of the slice block after Done when, which the write stage writes and the build copies into the briefs

**Why:** recommendation: Your answer of 7 December stands; only the count follows main. The last place keeps the five fields of main in their order, so a block from before this change differs only by a missing last line, as a block of four fields does today for May affect. Sources: openspec/config.yaml:29 for the five fields; skills/slice-build/BRIEFS.md:20 for how the build reads an older block; evidence/01-evidence-reads-by-subagents, section 4, for the read rates. My judgement on the place in the block.

**Not chosen:**

- A line in the tasks: an Evidence line under the heading of the slice's tasks section, which the build copies into the briefs: The pointer stands apart from the slice block that both briefs quote, and a design with a Slices section has two places to read for one slice
- No fixed place: the build session picks the files for each brief when it writes it, from the design and the evidence folder: It is what happens today in 52 of 219 briefs: you do not see the choice at the plan gate, and it differs from session to session

---

### Seam of the rule of the unknowns: where do its tests go?

> The text of the skill files: unit tests under maintainer/ read skills/grilling/UNKNOWNS.md and the three texts that point at it, and look for the sentence of each rule

**Why:** Your answer on the test seam of the skill wording: the text of the files, plus one live check by hand at verify. The repo tests skill wording at this one seam (claim on the design of decision-log-tool).

---

### Seam of the Evidence field: where do its tests go?

> The text of the files: unit tests under maintainer/ read both OpenSpec configs, the write stage and the input of the build

**Why:** Your answer on the test seam of the skill wording; the rule of the field is wording in two config files and two skill files.

---

### Seam of the check of a research note: where do its tests go?

> The text of the files: unit tests under maintainer/ read the research skill, the write stage and the table of the models

**Why:** Your answer on the test seam of the skill wording; the check is a sub-agent that a skill text starts, and no code runs it.

---

### Seam of the evidence in the briefs: where do its tests go?

> The text of the files: unit tests under maintainer/ read the briefs, the input of the build, the code review and the rule on the verify sub-agent

**Why:** Your answer on the test seam of the skill wording; the briefs are text that the session fills.

---

### Seam of what a real session does with the new text: where is it proven?

> Not proven by a test: one live check by hand at verify, in a scratch repo, reads the first answer, the ledger, the slice block and the two briefs

**Why:** Your answer on the test seam: an automated trial would start a real session at each test run, so it was not chosen; words in a file do not prove that an agent acts on them (evidence/01-evidence-reads-by-subagents).

---

### Does the sixth field raise the version of i2c.yaml?

> Yes: version 3, with a step of the migration program that changes only the line of the version, a section of the migration guide that names the two changed rules of the example OpenSpec config, and a record under maintainer/fixtures/setup-version/3/

**Why:** The repo guide says that a change of a file that setup writes into a repo raises the version (AGENTS.md:7); setup copies examples/openspec-config.yaml, whose design rule and tasks rule the field changes. Version 2 is the precedent: the same kind of change, and a step that changes only the line of the version.

---

### Seam of the version 3 of setup: where do its tests go?

> The command lines of the migration program and of the check script, run as commands on example files by tests under maintainer/, and the record test of the version, which reads the four places of the version and the hashes of the copied files

**Why:** The repo tests each step of the migration program as a command on an old example file (openspec/specs/config-migration/spec.md, Each step of the program has a test on an old file), and the four places of the version through the tree check and the record test (maintainer/test_setup_version.py). One seam, the one the repo uses.

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Which size does the sub-agent that checks a research note have? | Large, the size of the code review and of the verify sub-agent | agent |
| Where does the check of a research note write its result? | In a file of its own beside the note, in the evidence folder of the note: each checked claim, the source that was opened, and confirmed or not confirmed | agent |
| What does the Evidence field of a slice hold? | Each evidence file that the slice rests on, as a path inside the change folder with a few words on what it settles, or the word none; a change with no Slices section puts the same line under the heading of its tasks section; the build reads a slice with no such field as none | agent |
| Test seam of the skill wording: where do the tests of this change go? | The text of the files, plus one live check by hand at verify: a real explore on a small idea and one built slice in a scratch repo, read for the list of unknowns and for the evidence line of the briefs | owner |
| Which file holds the rule of the unknowns? | A new file UNKNOWNS.md in the grilling skill, beside LEDGER.md and RUN.md; the Idea skill, its write stage and the grilling skill point at it | agent |
| How does the Evidence field mark a file that the test writer may read? | The words outside tool in the few words of that file, in the same field | agent |
| What is the name of the file that holds the result of the check of a research note? | CHECK.md, beside the README.md of the note | agent |
| How does the size requirement with the check of a research note stay under the 500 characters of strict validation? | Reword the MODIFIED requirement: one table gives small to a lookup and a research run, medium to its five roles and large to its four roles, in a shorter form that keeps every role and every scenario name | agent |
| Which version is the oldest that still works after version 3? | Version 1 stays the oldest that works: a file of version 1 or 2 passes the check script with a line of news | agent |
| How is the step to version 3 laid out in the migration program? | As the step to version 2: a class of its own that copies the state of the file and sets the version to 3, needs no value, and stands as the third entry of STEPS; the record folder 3 holds the keys of version 2 and the new hash of the example OpenSpec config | agent |

### Which size does the sub-agent that checks a research note have?

> Large, the size of the code review and of the verify sub-agent

**Why:** The check judges the work of another agent, as the code review and the verify sub-agent do, and both have the size large (skills/grilling/MODELS.md:11). The note comes from the small model, so a check at the same size adds little. The check reads only the claims that the plan rests on, which bounds its cost. My judgement, not researched.

**Not chosen:**

- Medium, the size of the code writer
- Small, the size of the research run itself

---

### Where does the check of a research note write its result?

> In a file of its own beside the note, in the evidence folder of the note: each checked claim, the source that was opened, and confirmed or not confirmed

**Why:** A checker that edits the note it checks leaves no trace of what the note said before. A side step writes only into its folder and writes no ledger entry (skills/grilling/RUN.md, The folder of a side step), so the session writes the result into the ledger. My judgement, not researched.

**Not chosen:**

- In the note itself, as a mark on each claim

---

### What does the Evidence field of a slice hold?

> Each evidence file that the slice rests on, as a path inside the change folder with a few words on what it settles, or the word none; a change with no Slices section puts the same line under the heading of its tasks section; the build reads a slice with no such field as none

**Why:** In past builds a brief that named a file was followed by 28 of 32 writers, and a brief that named only the folder by 3 of 13 sub-agents (evidence/01-evidence-reads-by-subagents, section 4). The word none follows the Depends on field, and the line under the tasks heading follows the Seam line of a change with no Slices section (openspec/config.yaml:29). A change that was planned before this one has four fields, so the build must read it too.

**Not chosen:**

- The names of the evidence folders only

---

### Test seam of the skill wording: where do the tests of this change go?

> The text of the files, plus one live check by hand at verify: a real explore on a small idea and one built slice in a scratch repo, read for the list of unknowns and for the evidence line of the briefs

**Why:** recommendation: Earlier changes test skill wording at the text of the files, and the docs pass of the build left one live check by hand to verify (maintainer/test_docs_pass.py:1). The scan of past builds shows that words in a file do not prove that an agent acts on them: a link in the design led to a read in 1 of 33 cases (evidence/01-evidence-reads-by-subagents, section 4). So one live check is worth its cost for this change. My judgement.

**Not chosen:**

- The text of the files: unit tests under maintainer/ read each skill file, the two config files and the reference docs, and look for one sentence per rule: Misses whether a session that reads the text follows it
- A trial as an automated test: the test command starts a real session in a scratch repo and reads its ledger and its briefs: Misses nothing in principle, but it costs tokens on every test run and its result varies from run to run

---

### Which file holds the rule of the unknowns?

> A new file UNKNOWNS.md in the grilling skill, beside LEDGER.md and RUN.md; the Idea skill, its write stage and the grilling skill point at it

**Why:** Three texts settle a fact today, each in its own words. One file keeps the stop rule in one place, and the grilling skill already holds the other shared rule files.

**Not chosen:**

- The text of the Idea skill, repeated in the write stage and in the grilling skill

---

### How does the Evidence field mark a file that the test writer may read?

> The words outside tool in the few words of that file, in the same field

**Why:** One field stays one line to read at the plan gate, and the build picks the files of the test writer by two fixed words.

**Not chosen:**

- A sixth field of the slice that lists the files for the test writer

---

### What is the name of the file that holds the result of the check of a research note?

> CHECK.md, beside the README.md of the note

**Why:** The entry on where the check writes settled a file of its own beside the note. A fixed name lets a test and the build find it.

**Not chosen:**

- A section at the end of the note

---

### How does the size requirement with the check of a research note stay under the 500 characters of strict validation?

> Reword the MODIFIED requirement: one table gives small to a lookup and a research run, medium to its five roles and large to its four roles, in a shorter form that keeps every role and every scenario name

**Why:** The MODIFIED text is 514 characters, 14 over the warning of openspec validate --strict; the requirement on main holds 484 (claim on specs/sub-agent-models/spec.md:6). A shorter form of the list of roles keeps one requirement for one table.

**Not chosen:**

- Leave the requirement as on main, and add a requirement of its own: the check of a research note has the size large: The table that the requirement names would list every role but one, and a reader looks in two requirements for one table
- Keep the text and accept the warning of strict validation: The write stage runs openspec validate --strict, and a warning at each run hides a new one

---

### Which version is the oldest that still works after version 3?

> Version 1 stays the oldest that works: a file of version 1 or 2 passes the check script with a line of news

**Why:** Version 3 changes no key of i2c.yaml, as version 2 did not (skills/setup/check_config.py:126); a file of an older version holds every key that the plugin reads.

**Not chosen:**

- Version 2 becomes the oldest that works: a file of version 1 fails the check script until setup migrates it: Version 3 changes no key, yet every repo at version 1, this kit among them, would stop at each step command until its owner runs setup

---

### How is the step to version 3 laid out in the migration program?

> As the step to version 2: a class of its own that copies the state of the file and sets the version to 3, needs no value, and stands as the third entry of STEPS; the record folder 3 holds the keys of version 2 and the new hash of the example OpenSpec config

**Why:** The step to version 2 is the pattern (skills/setup/migrate_config.py:691), and its tests and spec name it; a third entry adds the least to read.

**Not chosen:**

- One generic step for each version that changes no key, used for version 2 and version 3: It changes the step to version 2, which the tests of version 2 hold as it is, for a saving of a few lines

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| What does the end of the word cap of the reference documents mean for the docs tasks? | No docs task replaces words to stay under a cap; each says what the docs must learn, and the plan drops its sentences on the cap | agent |
| How is the change cut into slices? | Five slices: S1 the unknowns; S2 the sixth field in both OpenSpec configs with version 3 of setup; S3 the field in the write stage and the build; S4 the check of a research note; S5 the evidence in the briefs | agent |

### What does the end of the word cap of the reference documents mean for the docs tasks?

> No docs task replaces words to stay under a cap; each says what the docs must learn, and the plan drops its sentences on the cap

**Why:** The tree check counts no words of the reference documents since the change idea-stages-and-ledger (maintainer/check_tree.py); the cap was a constraint of the plan of 8 December, not a decision.

**Not chosen:**

- Keep the old habit: each docs task still replaces words, with no cap to hold: It cuts docs for a number that no check holds any more, against the rule that reference docs have no word limit

---

### How is the change cut into slices?

> Five slices: S1 the unknowns; S2 the sixth field in both OpenSpec configs with version 3 of setup; S3 the field in the write stage and the build; S4 the check of a research note; S5 the evidence in the briefs

**Why:** The edit of the example config and the version raise must land in one slice, so they form S2; the field in the write stage and the build is its own capability on top of the rule. S1 needs no other slice; S4 and S5 build on S3.

**Not chosen:**

- Four slices as in the plan of 8 December, with version 3 added to the slice of the Evidence field: One slice of about ten tasks across the configs, two skill files, the migration program, its guide and two reference documents
- Five slices with version 3 as a slice of its own after the Evidence field: The slice of the field leaves the tests red: the record test of the version fails as soon as the example config changes (maintainer/test_setup_version.py:272)
