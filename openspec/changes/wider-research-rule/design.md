# Design

## Context

Three texts say today when a fact gets a side step, each in its own words:

- `skills/idea/SKILL.md` (the facts before the grill) sends a claim to a prototype only when it rests on what a library or a tool does at run time. A claim that stays open is an assumption only when the design rests on it.
- `skills/grilling/SKILL.md` (Facts are yours, decisions are the owner's) starts research for a wide search and a prototype when only running code can settle a fact.
- `skills/idea/WRITE.md` (the open assumption of the write stage) runs a side step for a fact that the design rests on and that only running code or a wider search can settle.

All three react to a fact that the session noticed. None asks the session to look for what it does not know.

A kept side step writes into `evidence/<nn>-<name>/`, and the write stage moves that folder into the change folder. The briefs of the build take the `context` text and the `contextFiles` paths of `openspec instructions apply`, which hold the proposal, the delta specs, the design and the tasks. No brief names an evidence file. A research run is a sub-agent of the size `small`, and nothing checks its note.

Two side steps of this run measured what follows from that. Their folders are part of this change:

- `evidence/01-evidence-reads-by-subagents/`: a scan of the sub-agents of past builds. Of 219 sub-agents whose change held evidence, 34 read a file of it. A brief that named a file led to a read by 28 of 32 writers; a brief that named nothing, by 3 of 167; a brief that named only the folder, by 3 of 13. A link in the design led to a read in 1 of 33 cases. Of the writers that read evidence, 5 of 15 test writers took a test value or a fixture from it, and 8 of 18 code writers took code or values.
- `evidence/02-context-volume-and-agent-quality/`: a source note on context and agent quality. A fact that a sub-agent lacks and that its work depends on helps it. Volume beyond such facts adds cost and often lowers quality. Files that an agent wrote and nobody checked scored below no files. A reviewer does best without the reasoning of the author, and a test writer needs the spec and not the reasoning behind it.

Constraints: the ledger tool stays as it is. The reference documents hold 19,127 words against a cap of fewer than 19,166, so a docs task replaces words. `maintainer/check_tree.py` holds fixed phrases of the skill texts, so a sentence that carries one keeps it, or the phrase changes in the same task.

## Goals / Non-Goals

**Goals:**
- The owner sees, before the first question, what the session did not know.
- Each unknown ends in one of two states that the owner can check: a claim with a source, or an open claim that the grill asks.
- A writer of the build reads the file that holds a fact its work depends on, because its brief names that file.
- No line of a research note reaches a writer before a second agent has opened its sources.
- The code review, the docs writer and the sub-agent that runs verify stay without the evidence.

**Non-Goals:**
- A change of `skills/ledger/ledger.py` or of the form of `questions.yaml`.
- A check of the files of a prototype or of a runnable check.
- A budget of tool calls or of time for a research run.
- Giving a writer the whole evidence folder.

## Decisions

### Every unknown is researched, and an experiment runs where one can

The Idea phase settles each unknown: by reading where that gives a source, else by a research run, and by a prototype or a runnable check where one can run and the answer is not clear from reading. This is the owner's answer. The condition of today (only what running code or a wider search can settle, and only when the session names it) was not chosen, because it leaves every guess that the session did not notice.

### The trigger is a list, not a judgement

The first answer of the Idea phase holds an `Unknowns:` list beside the `Checked claims:` list: each written assumption, and each topic on which the session can state no claim with a source. The list stands also when it holds the one word `none`. A list makes the session look, and gives the owner one place to see what was not known. This is the owner's answer. A rule that research starts whenever something looks unclear was not chosen: it depends on the session noticing. Research on every topic of the idea, unclear or not, was not chosen: it costs without a bound.

### An unknown is an open claim, worded as a guess

Each line of the list goes into the ledger as a claim with the mark `open` before its lookup, and it states what the session guesses. The lookup then sets `true` or `false` and the source. The guess written first shows later how often the session guessed wrong, and the ledger tool writes such a claim today, so no tool change is needed. This is the owner's answer. A new list in the ledger beside `claims` was not chosen: it needs a tool change and a second place to read.

### A decided small change writes the list too

The Idea phase has no fast path: a decided small change gets the same grill with no question, and the session still looks up the facts and writes the claims. The list belongs to that lookup, so it is written there too. The rule of `skills/idea/SKILL.md` settles this. An exemption for small changes was not chosen: a small change rests on guesses as easily as a large one.

### The side-steps switch still stops every side step

With `parts.side_steps` set to `off`, no research run and no experiment starts. Each unknown that reading does not settle goes to the owner as a question. The rule of `skills/grilling/SKILL.md` settles this. A widened rule that starts research in a repo that switched side steps off was not chosen: the switch is the owner's.

### The research on one unknown stops at a source

An unknown is settled when the session can state its claim with a source. When the sources conflict, one more pass follows. When that pass does not settle it, the claim keeps the mark `open`, no third pass starts, and the grill asks the owner. This is the owner's answer. It gives each line an end that can be checked. A budget of tool calls was not chosen: a number does not say whether the fact is known. Research until the session is sure was not chosen: it has no end.

### An unknown that nothing settles is asked

A line that no reading and no side step can settle stays an open claim, and the grill puts it to the owner, as `skills/idea/SKILL.md` says for an open claim that the design rests on. Recording it as settled with a note was not chosen: the grilling skill forbids recording an open assumption as settled.

### One file holds the rule

A new file, `skills/grilling/UNKNOWNS.md`, holds what an unknown is, the list, how a line is settled and when the research on a line stops. `skills/idea/SKILL.md`, `skills/idea/WRITE.md` and `skills/grilling/SKILL.md` each point at it where they settle a fact, and keep their own sentence on what they do with the finding. `skills/grilling/` holds the other shared rule files (`LEDGER.md`, `RUN.md`, `SEAM.md`). Repeating the rule in the three texts was not chosen: they differ in their wording today.

### Both halves go into one change

The wider research and the way its evidence reaches the writers are one change. More research with no way to the writers adds notes that 3 of 167 sub-agents read. A way to the writers with no check hands them unchecked notes. This is the owner's answer. Two changes were not chosen for that reason.

### A slice names its evidence in a fifth field

A slice block gets the field `Evidence:` on one line after `Done when:`. It holds each evidence file that the slice rests on, as a path inside the change folder with a few words on what the file settles, or the one word `none`. The field is the owner's answer; what it holds is an assumption of this design. The scan showed that only a named file is read, and that a link in the design text is not. The owner also reads the field at the plan gate. The names of the evidence folders alone were not chosen: a brief that named only the folder led to a read by 3 of 13 sub-agents. A list in the design text was not chosen: the build reads the slice block, not the text.

In a change with no `## Slices` section, a slice that rests on evidence holds the same line directly under the heading of its tasks section, as the `Seam:` line does. The check of the change folder in the write stage finds a named path that is no file, and the field is corrected before the plan commit.

### The words `outside tool` pick the files of the test writer

A file that shows how a library or a tool outside the repo behaves carries the words `outside tool` in its few words. The build gives the test writer only those files. One field stays one line, and two fixed words can be found by the session and by a test. A sixth field for the test writer was not chosen: it doubles the lines of a block for a case that most slices do not have. This is an assumption of this design.

### A plan from before the field still builds

The build reads a slice with no `Evidence:` field as a slice that rests on no evidence. A repo that is set up keeps its own copy of the design rule with four fields until its owner updates it, and a parked change keeps its blocks. A refusal of a block with four fields was not chosen: it would stop every parked change. This is an assumption of this design.

### A fresh sub-agent checks a research note before a writer reads it

Before the write stage names a research note in an `Evidence:` field, a fresh sub-agent checks it: for each claim of the ledger that cites the note and that the plan rests on, it opens the sources that the note gives, and marks the claim `confirmed` or `not confirmed`. This is the owner's answer. A research run is a sub-agent of the size `small`, and unchecked files of an agent scored below no files in the source note. A check by the session that started the research was not chosen: it holds the question and expects the answer. No check was not chosen for the reason above.

Four points of the check are assumptions of this design:

- The sub-agent has the size `large`, because it judges, as the code review does. `skills/grilling/MODELS.md` gets the role.
- It writes its result into `CHECK.md` beside the `README.md` of the note, and changes no word of the note. A mark inside the note was not chosen: the note stays what the research wrote.
- It covers research notes only. The files of a prototype or of a runnable check hold the command and its output, so a reader can run them again.
- It runs in the write stage, and only for a note that a slice names. A check of every note at the moment its research run reports was not chosen: a note that only answered a question of the grill reaches no writer.

### A claim that the check does not confirm is open again

The session sets that claim to `open`, makes one more research pass, and asks the owner when that pass does not settle it. No `Evidence:` field names the note for that claim before it is settled. Keeping the claim as the note wrote it, with the result of the check beside it, was not chosen: a writer would read both and pick one. This is an assumption of this design.

### The code writer takes facts and exact values, and no code

The brief of the code writer names each file of the `Evidence:` field of its slice with what it settles, and says that facts and exact values come from the file (a version, a hash, the shape of an answer of a tool) and that no code of a prototype or of a check script goes into the product. The scan found that 8 of 18 code writers that read evidence took code or values from it, and the prototype skill says that prototype code never becomes product code. A brief with no limit was not chosen for that reason. This is an assumption of this design.

### The test writer gets only the evidence on outside tools

The brief of the test writer names the files that carry the words `outside tool`, for its stand-ins and fixtures. Every expected value of the product still comes from the spec or its worked examples. This is the owner's answer. A stand-in for an outside tool is right only when it has the shape of the real answer, which the spec does not hold. The whole evidence of the slice was not chosen: 5 of 15 test writers that read evidence took a test value from it, and a test that takes its value from the reasoning of the design tests the design, not the spec. No evidence was not chosen: the test writer would guess the shape.

### The code review, the docs writer and the verify sub-agent get no evidence

The prompt of the code review names no evidence: this is the owner's answer, and the source note says that a reviewer does best without the reasoning of the author. The docs writer reads the diff and the planning files, and the sub-agent that runs verify gets nothing of the build by the rule of `skills/grilling/AUTONOMY.md`; neither gets evidence, which is an assumption of this design. These three texts do not change. The build tests them as they are.

### The tests read the text of the files, and one live check runs at verify

The unit tests under `maintainer/` read each skill file, the two config files and the reference documents, and look for the sentence of each rule. One live check by hand at verify runs the changed texts in a real session (The live check, below). This is the owner's answer. The scan showed that words in a file do not prove that an agent acts on them, so text tests alone were not chosen. A trial as an automated test was not chosen: the test command would start a real session at each run.

### The glossary gets the word Unknown

`GLOSSARY.md` defines Unknown: a fact that the work rests on and that the session cannot state with a source yet. This is the owner's answer. The write stage wrote the term, and the plan commit carries it.

### This design keeps four fields

The slice blocks below hold the four fields of the design rule in force. The briefs of the build of this change are the briefs from before the change, so a fifth field would name files that no brief passes on. The two evidence folders are named in the Context section. This follows the rule of `openspec/config.yaml`.

## The live check

Verify runs it once, by hand, in a scratch repo with the plugin of this branch:

1. Start `/idea-to-code:idea` on a small idea that holds one written assumption and rests on one outside tool. The first answer must hold the `Unknowns:` list with a line for each, and the ledger must hold each line as a claim with the mark `open` before its lookup.
2. Let the run write its change, with one slice that rests on a research note and on a runnable check of the outside tool. The slice block must hold the `Evidence:` field, the note must have a `CHECK.md` beside it, and the runnable check must carry the words `outside tool`.
3. Build that slice. The brief of the code writer must name both files; the brief of the test writer must name the runnable check only.

The verify report gives each of the three points its result. A point that does not hold is a finding.

## Risks / Trade-offs

- [More research runs make the Idea phase slower and dearer] → reading comes first, a research run is a sub-agent of the size `small`, and the stop rule ends each line at a source or after one more pass.
- [A session writes `none` to skip the list] → the list stands in the first answer where the owner reads it, and the live check starts from an idea with a written assumption.
- [The check of a note is one more sub-agent of the size `large`] → it runs only for a note that a slice names, and only on the claims that the plan rests on.
- [A writer still copies code from a prototype] → the brief states the limit, and the code review reads the diff against the written standards as before.
- [The words `outside tool` are left out of a field] → the test writer then gets no evidence, which is the state of today, and the plan gate shows the field.
- [A repo that is set up keeps the design rule with four fields] → the build reads such a block as a slice with no evidence, and setup copies the new rule into a new repo.
- [The reference documents are 39 words under their cap] → each docs task replaces words, and the tree check fails at the cap.

## Slices

### S1: The unknowns

Delivers: the unknowns scenarios An idea with a written assumption, A topic with no claim, Nothing is unknown, A decided small change, The guess comes first, The lookup settles the guess, Reading settles it, Reading does not settle it, An experiment can run, Side steps are off, A source is found, The sources conflict, The second pass does not settle it, A new unknown in the write stage and A text of the flow settles a fact; the side-steps scenarios An assumption shows up in the write stage and A finding overturns a settled entry; and the question-ledger scenario An unknown before its lookup.
Seam: the text of `skills/grilling/UNKNOWNS.md`, `skills/idea/SKILL.md`, `skills/idea/WRITE.md`, `skills/grilling/SKILL.md`, `skills/grilling/LEDGER.md`, `docs/reference/idea.md` and `workflow.html`, read by unit tests under `maintainer/`
Depends on: none
Done when: the text tests find the list, the guess before the lookup, the three ways to settle a line and the stop rule in `skills/grilling/UNKNOWNS.md`, find its name in the three texts that settle a fact, and find the stop rule in no other skill file

### S2: The Evidence field

Delivers: the evidence-for-writers scenarios A slice that rests on a research note, A slice with no evidence, A file on an outside tool, A small change, The example config, A named file is missing and A plan with four fields.
Seam: the text of `openspec/config.yaml`, `examples/openspec-config.yaml`, `skills/idea/WRITE.md`, `skills/slice-build/SKILL.md` and `docs/reference/idea.md`, read by unit tests under `maintainer/`
Depends on: none
Done when: the text tests find the five fields in the design rule of both config files, the `Evidence:` line in the tasks rule of both, the field and its check in the write stage, and the sentence of the build that reads a block with no such field as a slice with no evidence

### S3: The check of a research note

Delivers: the evidence-for-writers scenarios A note that a slice rests on, The note stays as it was written, A note that no slice names, The files of a runnable check, One claim is not confirmed, The field leaves the claim out and The second pass on a claim that was not confirmed; and the sub-agent-models scenario The check of a research note.
Seam: the text of `skills/research/SKILL.md`, `skills/idea/WRITE.md` and `skills/grilling/MODELS.md`, read by unit tests under `maintainer/`
Depends on: S2
Done when: the text tests find the check before the field names a note, its brief, the file `CHECK.md`, the size `large` in the table of the models, and the claim that goes back to `open`

### S4: The evidence in the briefs

Delivers: the evidence-for-writers scenarios A slice with evidence, A slice with none, The limit on what the code writer takes, A slice with a file on an outside tool, A note on the design, Expected values stay with the spec, The code review of a change with evidence and The docs writer and the verify sub-agent.
Seam: the text of `skills/slice-build/BRIEFS.md`, `skills/slice-build/SKILL.md`, `skills/code-review/SKILL.md`, `skills/grilling/AUTONOMY.md` and `docs/reference/build.md`, read by unit tests under `maintainer/`
Depends on: S2
Done when: the text tests find the evidence input with its limit in the brief of the code writer, the input for files on outside tools in the brief of the test writer, and no path under `evidence/` in the brief of the docs writer, in the prompt of the code review and in the rule on the brief of the verify sub-agent
