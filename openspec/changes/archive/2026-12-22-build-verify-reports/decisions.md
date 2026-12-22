# Decisions

The context tool printed this file from the log. Do not edit it: the next print writes it again.

## Least confident

### What does a caller of the findings tool add for the plain explanation?

> add takes --plain <text> or --plain-file <path>: what is wrong and why it matters, in two to four sentences, for a junior developer who has not seen the code. A record of the kind finding needs one of the two, and the tool refuses the call without it, with exit 2. The other kinds may hold one. explain --change <name> --pass <n> prints the explained file of the pass in Markdown: for each finding a heading with its number and its check in plain words, the plain explanation, the place with the code lines around it at the last commit of the pass, what its route or its outcome means in plain words where the record holds one, and the exact record; then the leads, the items outside the change and the answered records, each with its plain explanation where it holds one. report prints as today. A record from before the change holds no plain explanation, and explain prints its one-sentence why in that place.

**Doubt:** A reader at a small model size may write a weak explanation, and one free text gives the tool nothing to check but that it is there.

### What does an agent do when the Inbox answers an explained round with the advice to be more succinct?

> It keeps the forms of the skill, and the forms hold the length: at most three sentences on what a question is about, one shown block, one sentence on the cost and one per choice on what it leads to; a longer explanation goes into an attached file, and a message outside a round stays near 300 words

**Doubt:** The limits per part are a guess: a real round may need more room, or still run long.

### In what form does the log of a run hold the stage?

> A record type of its own, stage

**Doubt:** The stage names stand in three places then (the docs spec, the runner and the type file), and they can drift apart unless one list feeds the others.

### When does the tool send a message itself, and when does it print it?

> It sends where the shell names the session, and prints elsewhere

**Doubt:** Not tried from Antigravity: the help of Plannotator leaves it out of its list, and a way to name the session there may exist.

### How does a session send a round again after a failed send?

> It runs the same command again

**Doubt:** A send that reached the Inbox and whose answer was lost on the way back is written as not sent; the reader must then mark it as sent at its next read.

### Does the tool hold a form for an action item?

> No, an action item goes in a free message

**Doubt:** The Done of the owner on an action item then stands in no record of the log, only in the thread.

### Which sends does change 1 leave to the session?

> The first message that starts a thread, and every send of the debt skill

**Doubt:** The first message of a run stays hand-written, so its form can drift from the forms of the tool.

### Where do the tests of the message tool go?

> The command line of context-send, with a stand-in program for Plannotator

**Doubt:** The stand-in can drift from what the real script command answers; only the one real test would show it, and it is skipped on the host.

### What does a caller of context-send type, and what does it get?

> Three words with few options: ask, stage and say; one line back for each record and each send

**Doubt:** A message that needs a field of the Inbox that no option names, such as a picture choice or an approval of a file, cannot be sent; the option list will grow.

### What does a stage record hold, and where do the stage names live?

> The name and the slice in the record; the names of each phase as data in the type file

**Doubt:** A list of names inside a type file is a key that the loader of the types may refuse today; then the loader changes too.

### How does a send of the command reach the log so that the reader writes no second status?

> The command writes the sent status with the card id as ref, and the reader skips a card whose question holds that ref

**Doubt:** The key of a question is matched to its record by the first line of the question, as the reader does; two questions of one round with one first line cannot be told apart.

### What is the cut of change 1, the change message-tool?

> Six slices, with issue 78 as the first two

**Doubt:** S1 and S2 change skill text that S3 changes again, so the same sentences of the inbox skill are edited in three slices.

### What are the parts of change 1, the change message-tool?

> Five parts: the command context-send, the record type stage, the Inbox reader, the text of the skills, and the specs with the reference docs

**Doubt:** A later change may still want the hook to name the stage line of the resume print.

### How does the command name its session to Plannotator?

> With the option --session and the value of CLAUDE_CODE_SESSION_ID on every call

**Doubt:** In a Claude Code session the shell holds PLANNOTATOR_SESSION_TAG, so the option changes nothing there; it matters where that variable is missing.

### What does context-send do when it cannot send?

> With the switch off or no session it prints and exits 0; a failed send prints the chat form, names the cause and exits 1

**Doubt:** A free message or an opener can carry a home path to the Inbox; the Inbox is on the owner's own machine.

### What is the checklist that the command builds?

> One step for each phase, and in the build one step for each slice, from the log and the task file

**Doubt:** A build that runs its slices out of order can still hold more than twelve steps after the three folds; its messages then go out with no checklist.

### How does the replay of the core give the stage of a run?

> The type file of the stage holds a replay rule of the kind open that fills the list stages, and each reader takes the last record of it

**Doubt:** The kind is named open, and a stage record is never closed; a reader of the type file may look for what closes it.

### What does the opener of a design level say on what the level before settled?

> At Architecture design, Program design, and Slices and tests the command adds two parts between the diagram and the text of --file: the heading Settled at <level before> with one line for each decision and each answered question of the scope of that level, written since the newest stage record Intake of the Idea phase (the first line of the question, then the pick or the answer), or the sentence that nothing new was settled there; and one fixed sentence on what this level settles. Past twelve lines the body holds the count, and the command writes the whole list to a file of the run folder and attaches it. With the switch off it prints the same parts and the text of --file under the line of the stage names. Product design, and the openers of build, verify and Ship, stay as they are

**Doubt:** A line built from the first line of a question and its pick may read too terse for a reader who has not seen the question; the text of --file is then the only place for more.

### How does the send command withdraw a card, and how does it do so only once?

> Every message that the command sends names in its list supersedes the card of each question of the run that holds a status sent with a card of the thread, is settled by an answer that did not come from the Inbox or is dropped, and holds no status withdrawn. After a send that Plannotator took, the command writes one status withdrawn for each, which is a new state of the question type. A question that replaces an open question of the run holds a Replaces line with the card of that question in its block, the replaced question gets its status withdrawn, and the first-line check lets it keep the first line of the question that it replaces. When Plannotator refuses the message for that list (invalid_supersedes), the command sends it again with no list and says so in one line on standard error, as it does for a refused checklist

**Doubt:** The withdrawn card reads No longer applies and not answered, which may look to the owner as if the answer was lost.

### How does the command build the checklist of a run that is cut into parts?

> A run whose log holds a part event is a cut run. The phases and the stage records that count are those after the newest ended event of the step ship. Each part that ended is one step Part <n>: <name of the change>, done; each part to come is one step Part <n>, to do; the part in work keeps the steps of today (Idea, a step for each slice, Verify, Ship) between them, and its number is one more than the count of the parts that ended. When the list passes twelve steps, the parts that ended fold into one step and the parts to come into one step, before the folds of today. A run with no part event keeps the list of today

**Doubt:** The Idea phase of a later part runs before its own part event is written, so its number comes from a count of the ended parts; a run that parks a part and starts the next one out of order would be numbered wrongly.

### What is the cut of change 2, the change writing-for-owner?

> Eight slices. S1, an explained question in a round, is the tracer bullet: a question with the four answers and a yes for the test new goes through context-send ask as a section above its card, and a question with fewer than four answers or a yes with no part is refused. S2, every part of a question: the shown block, the cost and what each choice leads to, the quick questions together, the chat form, and every option of context-record add question. S3, the folder of the new skill in the list of skills, with the counts of skills. S4, the text of the skill writing-for-owner: its rules, its file on questions, its file on messages and the five roads to it. S5, what the level before settled, in the opener of a design level. S6, the checklist of a run cut into parts. S7, the cards that the command withdraws, with the Replaces line and the first-line check. S8, three rules in words: a plan of more than eight slices, one home for the question which run, and the sentence of the result gate on the verify report

**Doubt:** S3 adds the folder with a short skill file so that the check of the list passes, and S4 fills it. A reader of the branch between the two slices finds a skill that says little.

### Which sends of a run that reach the owner through other commands also get the four tests?

> Only a question that a session writes with context-record add question or with context-send ask. The cards that context-print batch builds from the suggestions of the capture hook, and a question that the converter writes from an old ledger, hold no answers and print as plain cards

**Doubt:** The batch card of a suggestion is the card that the owner could not follow in this run. It stays a plain card here, and the change build-verify-reports or a later change must give it its context.

### What does a caller of the question tool add for the four tests?

> An item of the file of context-send ask holds tests, an object with the four keys new, shape, weight and fork, each yes or no, and one part for each yes: topic (a text) for new, shows_file (the path of a file with one fenced block, kept in the record as shows) for shape, cost (a text) for weight, and leads on each choice for fork. context-record add question takes the same as --test <key>=<yes|no> four times, --topic, --shows-file, --cost, and --leads after a --choice. Both refuse, with exit 1 and nothing written: a question with fewer than the four answers or another key or value, a yes with no part, a part whose test is no, a file of shows that holds no fenced block or more than one, and a yes for fork on a card or on a text question, which have no choice to lead from. Each refusal names the test in words and the part that is missing. A question from before the change holds no answers and still passes the check of a log

**Doubt:** Every new question needs four answers, also a quick one in a fix round, and an agent may answer four no's to save the work; no test sees that.

### How does the drafter of a slice summary run?

> A fresh sub-agent at the size medium, in the foreground, after the code commit and before the next slice

**Doubt:** A foreground drafter adds 1 to 2 minutes a slice; if builds feel slower, a background drafter would be better.

### Which file does the owner get where the report of a verify pass is shown today?

> The explained file alone, at each place: after each pass, and at the start of Ship before the final review. It holds every record of the pass word for word beside its plain explanation, and it opens with the same three lines as the report

**Doubt:** The result gate reads the first lines of the report that is shown; if a later tool reads the attached file by its form, the explained file must keep those lines exactly.

### Do the summaries of the slices reach the final review of Ship?

> Yes, as attached files: the message of Ship that shows the explained file of the last pass before the final review attaches the summary of each slice too, and the writer of the review guide stays as it is

**Doubt:** A change of eight slices attaches eight more files beside the review; if that is too many, one file that joins them would be better.

### Which messages of change 3 get a word of their own in the send command?

> Only the message of a finished slice; a verify pass, a fix round and the hand-over go with say and an attached file, in a form of the skill on writing

**Doubt:** The three lines of the hand-over are then a rule in words; if sessions write long hand-overs, a word that counts the lines would hold the rule.

### What does the send command refuse in the summary of a slice?

> More than 250 words of prose, a second diagram, a second snippet, a snippet of more than 15 lines, no line on departures, and a slice with an open task

**Doubt:** A drafter can write the line on departures and still miss one; the check proves that the line is there, not that it is right.

### What happens when the send command refuses the summary of a slice?

> The drafter checks its own file with the print mode before it reports; a file still refused goes to a fresh drafter once, and after that to the owner as a question

**Doubt:** A build that stops for a summary is a high price; if it happens in practice, sending the refused summary as an attached file with a note would be better.

## Changed in the build

### What are the parts of change 1, the change message-tool?

- **Before:** Five parts: the command context-send, the record type stage, the Inbox reader, the text of the skills, and the specs with the reference docs
- **Now:** Five parts: the command context-send, the record type stage, the Inbox reader, the text of the skills, and the specs with the reference docs
- **Decided by:** agent

### What does context-send do when it cannot send?

- **Before:** With the switch off or no session it prints and exits 0; a failed send prints the chat form, names the cause and exits 1
- **Now:** With the switch off or no session it prints and exits 0; a failed send prints the chat form, names the cause and exits 1
- **Decided by:** agent

### What is the checklist that the command builds?

- **Before:** One step for each phase, and in the build one step for each slice, from the log and the task file
- **Now:** One step for each phase, and in the build one step for each slice, from the log and the task file
- **Decided by:** agent

### Which terms of change 2 go into the glossary, now that part has two meanings?

- **Before:** Explained question; Quick question; Part
- **Now:** Explained question; Quick question; Part of a run; Part of a question
- **Decided by:** owner

### How does the drafter of a slice summary run?

- **Before:** A fresh sub-agent at the size medium, in the foreground, after the code commit and before the next slice
- **Now:** A fresh sub-agent at the size medium, in the foreground, after the code commit and before the next slice
- **Decided by:** agent

### What path does the summary file of a slice take, and which commit carries it?

- **Before:** slices/S<n>.md in the change folder, carried by the next commit of the build (the next slice's first commit; for the last slice, the build report commit), linked from build-report.md and from the slice block in design.md
- **Now:** slices/S<n>.md in the change folder, carried by the next commit of the build: the first commit of the next slice; after the last slice, the docs commit, or the commit of the build report when no doc changed
- **Decided by:** agent

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| Does the build send a summary of each slice when the slice closes? | Yes, at the code commit, at most 250 words of prose, with a diagram or snippet | owner |
| Who drafts the slice summary? | A fresh sub-agent that reads the slice's two commits | owner |
| What counts toward the 250 words of a slice summary? | Prose only, with at most one diagram and one snippet of 15 lines, neither counted | owner |
| Which other reports does the flow add? | All five: Idea summary per design level, a message at once when a writer departs from the plan, a start message with a time estimate per writer, a Verify summary per fix round, a report on the docs pass and the whole suite at the end of the build | owner |
| Where does the rule that a session talks in the Inbox go? | The owner's own Inbox rules now, and the inbox skill of idea-to-code in this run | owner |
| When the owner types in the chat, where does the answer go? | In the chat; the Inbox gets only questions, gates and reports, and the chat gets one line with the thread link for those | owner |
| Where is each slice summary kept after it is sent? | One file per slice in the change folder, committed with the next commit of the build | owner |
| Where does the time estimate in a writer's start message come from? | No estimate: the start message gives the start time and what the writer does | owner |
| What does the checklist do when a build has many slices? | Never fold the slices: the steps before the build fold into one, the steps after it into one, and past that the finished slices fold into one step | owner |
| What does the chat get when a run sends a report or a question to the thread? | One line: what went to which thread, with its link; an answer to the owner's own chat words stays in the chat | agent |
| Where do the reports of verify go with Plannotator on? | To the thread: the report of each pass and a summary of each fix round, and the chat gets one line with the link | agent |
| What does the thread get during a build? | Summaries only | owner |
| Where does a diagram of the stages, with the current one marked, open a stage? | Idea at each design level, verify at each pass, build and Ship once at their start | owner |
| Where does the explanation of the findings of verify go? | A short message, with every finding explained in an attached file | owner |
| Where is the level of each phase set? | Fixed in the skills | owner |
| Does the Idea phase explain as much as verify? | Yes: it explains and writes as to a junior developer | owner |
| What is the wish for more information in verify first about? | The questions: each carries the information and the diagrams that the owner needs for an informed decision | owner |
| How does a build show its progress? | A diagram of the slices with the finished ones marked, at the start of the build and in each slice summary | owner |
| How much context does a question carry? | A section per question, as in this message | owner |
| Does a round of several questions stay one message? | One message, a section per question | owner |
| How do quick questions stand in a round? | Together in the message as plain cards, with no section each; the round stays one message | agent |
| How does an agent judge how much context a question needs? | Four tests, and each yes adds its part | owner |
| What marks the tests commit of a slice to the owner? | Nothing in the thread: the checklist step of the slice turns to in work, as it does today | agent |
| How does the owner learn of a departure from the plan in a build? | The summary of the slice names each departure of that slice, and a departure that needs the owner is a question; no message of its own | agent |
| Does the message at a design level stop the Idea phase? | No: a stage opener is sent when Product design, Architecture design, Program design, and Slices and tests start; it takes the place of the summary per level, and it stops nothing | agent |
| Where does the report on the docs pass and the whole suite go? | Into the hand-over at the end of the build, in three lines (what was built, the docs and the tests, what comes next), with the build report as an attached file | agent |
| Which sends does change 1 leave to the session? | The first message that starts a thread, and every send of the debt skill | agent |
| When the checklist of a build would pass twelve steps, which steps fold? | Never fold the slices, as you answered | owner |
| In a build with no message at the tests commit, when does the checklist show a slice as in work? | The stage call updates the checklist, with no message | owner |
| Which of the four things found during change 1 go into change 2? | The checklist of a run cut into several changes; A question answered in the chat is marked answered in the Inbox; One home for the question which run; The result gate and the verify report | owner |
| Should the new skill keep the rule that the documents of a guided review come as attached files? | Keep the rule and add it to the requirements | owner |
| The word "part" now means two things. Which name should each thing get? | Two named terms: Part of a run and Part of a question | owner |
| Which terms of change 2 go into the glossary, now that part has two meanings? | Explained question; Quick question; Part of a run; Part of a question | owner |
| Should a fourth fix round fix the eight findings of pass 4, or should they go to the debt log so Ship can start? | Fix them in a fourth round | owner |
| Should a fifth fix round fix the four findings of pass 5, or should they go to the debt log so Ship can start? | Fix them in a fifth round | owner |
| Should the new skill keep its rule that a label of a choice says what happens to what, even when that makes the label longer? | Keep the rule and add it to the requirements | owner |
| How should verify go on after the three findings of pass 6? | Fix them in round 6, then a pass that reads only round 6 | owner |
| How should verify go on after the one finding of pass 7? | Fix the sentence in round 7, then a pass that reads only that commit | owner |
| What does the message of a finished slice hold? | The diagram of the slices with the finished ones marked, the summary of the slice, and the progress line of today as its last line | agent |
| What does the opener of a build draw? | The slices of the change with the finished ones marked, in place of the diagram of the six stages of a build | agent |
| Which file does the owner get where the report of a verify pass is shown today? | The explained file alone, at each place: after each pass, and at the start of Ship before the final review. It holds every record of the pass word for word beside its plain explanation, and it opens with the same three lines as the report | agent |
| Who gives the plain explanation of a finding that no reader of verify wrote? | Each caller that writes the record: the sub-agent of the mechanical checks, Ship for a conflict with the default branch and for a failed check of the host, and the session for a comment of the owner at the final review | agent |
| What does a fix round of verify send? | One short message when the round ends: what the round fixed, what stays open and what comes next, with the build report attached, whose section of the round holds the full list | agent |
| Do the summaries of the slices reach the final review of Ship? | Yes, as attached files: the message of Ship that shows the explained file of the last pass before the final review attaches the summary of each slice too, and the writer of the review guide stays as it is | agent |
| Do leads and items outside the change get a plain explanation too? | Yes, keep it as built | owner |

### Does the build send a summary of each slice when the slice closes?

> Yes, at the code commit, at most 250 words of prose, with a diagram or snippet

**Why:** Easier to follow along, and easier to give a relevant review at the end (answered in the thread Improve reporting on 2026-12-12).

**Not chosen:**

- No, the closed-slice message stays one line: The owner learns the slice only from the diff

---

### Who drafts the slice summary?

> A fresh sub-agent that reads the slice's two commits

**Why:** A summary to review against should come from the diff, not the writer's memory (answered in the thread Improve reporting on 2026-12-12).

**Not chosen:**

- The code writer, in its report: It describes its own intent

---

### What counts toward the 250 words of a slice summary?

> Prose only, with at most one diagram and one snippet of 15 lines, neither counted

**Why:** Diagram and code do not count (answered in the thread Improve reporting on 2026-12-12).

**Not chosen:**

- Everything, code and diagram included: Punishes a useful diagram

---

### Which other reports does the flow add?

> All five: Idea summary per design level, a message at once when a writer departs from the plan, a start message with a time estimate per writer, a Verify summary per fix round, a report on the docs pass and the whole suite at the end of the build

**Why:** The owner picked all five (answered in the thread Improve reporting on 2026-12-12).

**Not chosen:**

- Only the slice summary: The silent stretches stay

---

### Where does the rule that a session talks in the Inbox go?

> The owner's own Inbox rules now, and the inbox skill of idea-to-code in this run

**Why:** The owner picked the recommendation (answered in the thread Improve reporting on 2026-12-12).

**Not chosen:**

- Only this run: Nothing changes until the release

---

### When the owner types in the chat, where does the answer go?

> In the chat; the Inbox gets only questions, gates and reports, and the chat gets one line with the thread link for those

**Why:** When I type in the chat it is because I want to chat in the chat (answered in the thread Improve reporting on 2026-12-12).

**Not chosen:**

- In the Inbox, with one chat line that links to it: Breaks a chat conversation

---

### Where is each slice summary kept after it is sent?

> One file per slice in the change folder, committed with the next commit of the build

**Why:** It would be easier to read. We can leave a reference in the build report and in the design.md

**Not chosen:**

- A section per slice in the build report, which is committed in the change folder: The build report grows by about 250 words a slice
- Only in the run folder, outside the repo: Only this computer has it, and the archived change does not hold it

---

### Where does the time estimate in a writer's start message come from?

> No estimate: the start message gives the start time and what the writer does

**Why:** I never wanted to estimate time.

**Not chosen:**

- This build's own writers: the build records each writer's start and end, and the range comes from earlier writers of the same kind in this build: The first test writer and the first code writer give only their start time
- Earlier builds too: the range comes from the writer times of all runs of the repo: More code, and old runs hold no times, so it starts empty as well

---

### What does the checklist do when a build has many slices?

> Never fold the slices: the steps before the build fold into one, the steps after it into one, and past that the finished slices fold into one step

**Why:** If there are so many slices we need to find a way to splitup the change instead. What do you suggest we do?

**Not chosen:**

- Keep today's fold into one step 'Build': Large builds show no slices, as on 2026-12-09

---

### What does the chat get when a run sends a report or a question to the thread?

> One line: what went to which thread, with its link; an answer to the owner's own chat words stays in the chat

**Why:** The owner's answer on 2026-12-12: no copy in the chat. Recommended: One line: what went to which thread, with its link; an answer to the owner's own chat words stays in the chat

**Not chosen:**

- A short summary and the link, as Plannotator's rule says: The summary is the copy the owner wants gone

---

### Where do the reports of verify go with Plannotator on?

> To the thread: the report of each pass and a summary of each fix round, and the chat gets one line with the link

**Why:** The owner's answer on where a session talks: reports go to the Inbox, and the chat is for chat.

**Not chosen:**

- To the chat reply, word for word, as today: The owner reads runs in the Inbox and asked for no copies in the chat

---

### What does the thread get during a build?

> Summaries only

**Why:** Summary when each slice finishes. It would be more helpful to also show a diagram of the slices and which slice finished. It is a clear visualization of progress.

**Not chosen:**

- Summaries, and a message at each departure: More messages in a build with many retries
- Summaries, departures and a message when each writer starts: The most text, against your wish to minimize it

---

### Where does a diagram of the stages, with the current one marked, open a stage?

> Idea at each design level, verify at each pass, build and Ship once at their start

**Why:** In build showing each slice and the progress

**Not chosen:**

- In the Idea phase only: Verify, which should explain more, opens with no picture of where it is
- At every stage of every phase: Six more messages in a build that should be quiet

---

### Where does the explanation of the findings of verify go?

> A short message, with every finding explained in an attached file

**Why:** recommendation: It keeps the thread short and still explains every finding; a walkthrough can be tried later on a real pass.

**Not chosen:**

- Every finding explained in the thread: A long pass becomes several long messages, and Plannotator flags long messages
- A walkthrough with the code beside each finding: At most ten chapters, so findings share chapters; not tried yet for this use

---

### Where is the level of each phase set?

> Fixed in the skills

**Why:** recommendation: There is one user of the levels so far, and a setting can follow when a repo needs other defaults.

**Not chosen:**

- A setting in i2c.yaml, one key per phase, with these defaults: A new config version with a migration step, and about two more slices of code and tests

---

### Does the Idea phase explain as much as verify?

> Yes: it explains and writes as to a junior developer

**Why:** The owner's note: the Idea phase also gets the same style as verify, explain and write as if the user is a junior developer.

**Not chosen:**

- No: it only opens each stage with a diagram: A question of the design may assume what the owner has not seen

---

### What is the wish for more information in verify first about?

> The questions: each carries the information and the diagrams that the owner needs for an informed decision

**Why:** The owner's words: during the verify phase it may ask questions, and these questions usually need more context around the question, like information or diagrams to help the user understand the question fully so they make an informed decision.

**Not chosen:**

- The report of a pass: A question can still arrive with too little context

---

### How does a build show its progress?

> A diagram of the slices with the finished ones marked, at the start of the build and in each slice summary

**Why:** The owner's notes: it would be more helpful to also show a diagram of the slices and which slice finished; in build showing each slice and the progress.

**Not chosen:**

- The checklist only: Progress shows only as a list of steps

---

### How much context does a question carry?

> A section per question, as in this message

**Why:** We need to figure out a way to judge how complex a question is so that the context for the user is scaled based on how complex it is. Easier questions don't require much extra information.

**Not chosen:**

- A lighter form: two or three more sentences, and a diagram only when you ask: You may still have to ask what a question is about
- The full form, plus a file with every detail of each question: More to read, and more for the agent to write for every question

---

### Does a round of several questions stay one message?

> One message, a section per question

**Why:** tiny/quick questions can be allowed to be in one message

**Not chosen:**

- One message per question, sent together: Several notifications, and the round is spread over the thread
- The cards in the message, the context in one attached file: The context is a click away from its card

---

### How do quick questions stand in a round?

> Together in the message as plain cards, with no section each; the round stays one message

**Why:** The owner's note: tiny or quick questions can be allowed to be in one message; and easier questions do not require much extra information. Recommended: Together in the message as plain cards, with no section each; the round stays one message

**Not chosen:**

- Each quick question gets a short section of its own: A heading and a paragraph for a question that needs neither

---

### How does an agent judge how much context a question needs?

> Four tests, and each yes adds its part

**Why:** recommendation: A yes or a no can be checked, and it can be held against the question afterwards; a size cannot.

**Not chosen:**

- Three sizes that the agent picks: quick, standard or full: Picking a size is a judgement with no test, so two agents pick differently
- By weight alone: only a decision that is hard to undo gets the full section: A light question about something new to you still arrives bare

---

### What marks the tests commit of a slice to the owner?

> Nothing in the thread: the checklist step of the slice turns to in work, as it does today

**Why:** 

**Not chosen:**

- The start message of the code writer names the commit: One more message per slice, in a build that the owner wants quiet

---

### How does the owner learn of a departure from the plan in a build?

> The summary of the slice names each departure of that slice, and a departure that needs the owner is a question; no message of its own

**Why:** 

**Not chosen:**

- A message at each departure: Text in the middle of a slice, which the owner wants gone

---

### Does the message at a design level stop the Idea phase?

> No: a stage opener is sent when Product design, Architecture design, Program design, and Slices and tests start; it takes the place of the summary per level, and it stops nothing

**Why:** 

**Not chosen:**

- Yes: the owner approves each level: A stop at each level, which the phases review ruled out

---

### Where does the report on the docs pass and the whole suite go?

> Into the hand-over at the end of the build, in three lines (what was built, the docs and the tests, what comes next), with the build report as an attached file

**Why:** 

**Not chosen:**

- A message of its own before the hand-over: One more message in a quiet build

---

### Which sends does change 1 leave to the session?

> The first message that starts a thread, and every send of the debt skill

**Why:** The thread of a run is made before its run folder, and the debt skill is no run. The tool works on the log of a run, so it starts where a run folder exists.

**Not chosen:**

- None: Both happen where no run folder exists, so the tool has no log to record in.

---

### When the checklist of a build would pass twelve steps, which steps fold?

> Never fold the slices, as you answered

**Why:** 

**Not chosen:**

- One step Build, as the approved plan says: A large build shows no slices, which you turned down.
- No checklist above twelve steps: A build of ten or more slices has no checklist at all.

---

### In a build with no message at the tests commit, when does the checklist show a slice as in work?

> The stage call updates the checklist, with no message

**Why:** 

**Not chosen:**

- Leave it: a step changes with the next message: In a quiet build no slice ever shows as in work, against the plan.

---

### Which of the four things found during change 1 go into change 2?

> The checklist of a run cut into several changes; A question answered in the chat is marked answered in the Inbox; One home for the question which run; The result gate and the verify report

**Note:** The owner gave no note.

---

### Should the new skill keep the rule that the documents of a guided review come as attached files?

> Keep the rule and add it to the requirements

**Why:** 

**Not chosen:**

- Take the rule out of the skill: Until then, agents may send a review with no files, and you have to ask again.

---

### The word "part" now means two things. Which name should each thing get?

> Two named terms: Part of a run and Part of a question

**Why:** 

**Not chosen:**

- A new word for questions: each yes adds a piece: Many sentences change, and the requirements of the change are reworded.
- Keep it as it is: The glossary and the texts stay in conflict; the finding goes to the debt log.

---

### Which terms of change 2 go into the glossary, now that part has two meanings?

> Explained question; Quick question; Part of a run; Part of a question

**Why:** Answered in the thread on the question of the word part, msg_01MA9E91W6PVXNRVDH8RS405KE

**Not chosen:**

- Explained question; Quick question; Part: One term with two meanings

---

### Should a fourth fix round fix the eight findings of pass 4, or should they go to the debt log so Ship can start?

> Fix them in a fourth round

**Why:** 

**Not chosen:**

- Keep them as debt and start Ship: The change merges with eight known untrue or incomplete sentences.

---

### Should a fifth fix round fix the four findings of pass 5, or should they go to the debt log so Ship can start?

> Fix them in a fifth round

**Why:** 

**Not chosen:**

- Keep them as debt and start Ship: A refused stage leaves a stray file, and the reference says two untrue things.

---

### Should the new skill keep its rule that a label of a choice says what happens to what, even when that makes the label longer?

> Keep the rule and add it to the requirements

**Why:** 

**Not chosen:**

- Drop the rule from the skill: A short label can be read the wrong way, as happened in this run.

---

### How should verify go on after the three findings of pass 6?

> Fix them in round 6, then a pass that reads only round 6

**Why:** 

**Not chosen:**

- Fix them in round 6, then a full pass: It will likely find a few more sentences, and the loop goes on.
- Keep them as debt and start Ship: The code gap and two untrue sentences merge with the change.

---

### How should verify go on after the one finding of pass 7?

> Fix the sentence in round 7, then a pass that reads only that commit

**Why:** 

**Not chosen:**

- Keep it as debt and start Ship: The reference merges with one sentence that is false.

---

### What does the message of a finished slice hold?

> The diagram of the slices with the finished ones marked, the summary of the slice, and the progress line of today as its last line

**Why:** The owner picked the summary and the diagram. The progress line stands in the message of a closed slice today (skills/slice-build/SKILL.md:101), and three requirements of the specs name it; the diagram shows the slices and the line shows the tasks, so the two say different things.

**Not chosen:**

- The diagram and the summary, with no progress line: The count of tasks that the owner reads today is lost, and it costs one line that the send command writes

---

### What does the opener of a build draw?

> The slices of the change with the finished ones marked, in place of the diagram of the six stages of a build

**Why:** The owner's answers: a diagram of the slices at the start of the build and in each slice summary, and in a build the diagram shows each slice and the progress. A build that resumes opens again, and its diagram then marks the slices that are finished.

**Not chosen:**

- Both diagrams, the stages and the slices: Two diagrams in the first message of a build that the owner wants quiet, and the six stages of a build say little to the owner

---

### Which file does the owner get where the report of a verify pass is shown today?

> The explained file alone, at each place: after each pass, and at the start of Ship before the final review. It holds every record of the pass word for word beside its plain explanation, and it opens with the same three lines as the report

**Why:** The owner's answer: a short message, with every finding explained in an attached file. Today the report is that file (skills/verify/SKILL.md:74, skills/ship/SKILL.md:40), so the explained file takes its place where a person reads it; the report stays as a print of the tool.

**Not chosen:**

- Both files, the report and the explained file: Two files that hold the same records, and the owner has to open both

---

### Who gives the plain explanation of a finding that no reader of verify wrote?

> Each caller that writes the record: the sub-agent of the mechanical checks, Ship for a conflict with the default branch and for a failed check of the host, and the session for a comment of the owner at the final review

**Why:** The owner settled that the one who finds a problem explains it and that the tool refuses a finding with no explanation. Three kinds of caller write a finding (skills/slice-build/READERS.md:15, skills/ship/FAILURES.md:9 and 19, skills/slice-build/FIX-ROUND.md:48), so each of them gives one.

**Not chosen:**

- Only the readers of verify, and the tool takes a record of the other callers with none: The explained file would hold findings with no explanation, and those are the ones that stop a run

---

### What does a fix round of verify send?

> One short message when the round ends: what the round fixed, what stays open and what comes next, with the build report attached, whose section of the round holds the full list

**Why:** The owner's answer: the report of each pass and a summary of each fix round go to the thread. The full report of a round is already written into build-report.md under the heading Fix round (skills/slice-build/FIX-ROUND.md:29).

**Not chosen:**

- The full list of the round in the message: A long message for a round of many findings, and the Inbox flags long messages

---

### Do the summaries of the slices reach the final review of Ship?

> Yes, as attached files: the message of Ship that shows the explained file of the last pass before the final review attaches the summary of each slice too, and the writer of the review guide stays as it is

**Why:** The owner's reason for the summaries: easier to follow along, and easier to give a relevant review at the end. The skill on writing already says that a document the owner reads beside a guided review goes to the thread as an attached file (skills/writing-for-owner/SKILL.md, What has a shape is drawn).

**Not chosen:**

- The writer of the review guide reads the summaries and builds its chapters on them: The guide would lean on a summary in place of the diff, and the form of the guide was settled in another run
- Nothing: the summaries stand in the change folder and in the thread: The owner asked to read them again at the final review, and would have to look for them

---

### Do leads and items outside the change get a plain explanation too?

> Yes, keep it as built

**Why:** 

**Not chosen:**

- No, findings only: A lead shows only its one-sentence why, in the words of a reader who knows the code.

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| A record from before the change still prints | public-contract | Changes that are archived, in this repo and in every repo that uses the plugin, hold findings files in the form of today; a tool that refuses them breaks the report of every earlier pass. | agent |
| The explained file shows code lines only from files of the repo | security | The place of a record is text that a sub-agent writes or that a person edits in a file; a tool that reads any path it names could copy a file from outside the repo into a message. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Where do the rules on how to write to the owner live? | In a separate skill for style and communication | owner |
| Does a tool hold the new rules on diagrams and questions, or do words in the skill hold them alone? | A tool draws the diagrams, and the question tool asks the four tests | owner |
| Who writes the plain explanation of a finding of verify? | The reader that found it, into its record | owner |
| What is the name of the new skill on how to write to you? | writing-for-owner | owner |
| Where do the forms of the new messages live? | In the new skill writing-for-owner, one form per kind of message; the inbox skill keeps where a message goes and the question card, and each step skill points to the new skill | owner |
| Where do the tests of the text parts go? | No test seam for the wording: the new skill and the pointers in the other skills are text that an agent follows, and the suite holds no word test. The tree check holds the list of skill folders and every link between skill files. | agent |
| Where do the tests of the plain explanation of a finding go? | The command line of findings.py, run on the change folder of a temporary git repo, as its tests do today. Catches: the refusal of a finding with no plain explanation, the printed file with the code lines of each place, a findings file from before the change that still reports. Misses: whether an explanation is good. | agent |
| Where do the tests of the list of skills and of the stage names go? | The command line of the tree check on a copy of the repo, and the tests of the reference docs, as today. Catches: a missing or an extra skill folder, a broken link between skill files, a stage name of the message tool that differs from the reference docs. Misses: nothing of this part. | agent |
| Which behaviours of the owner's answers does no seam catch? | That a session sends each message at its moment and in its place: the stage opener, the slice summary with its diagram, the quiet build, the answer in the chat, the checklist that keeps each slice, the proposal of parts above eight slices, and the level of explanation. Each is a rule in words and is not proven by a test, because no seam reaches what a session sends. The tools prove what they print and what they refuse. | agent |
| Is every message of a run sent by the tool? | Yes: every message, and a free answer goes from a text file that the agent writes | owner |
| How does the tool know the stage of a run? | run.yaml holds the phase and the stage: the agent records each stage as it starts, with one short call, and the tool reads the stage and the one before it from there | owner |
| What are the parts of the change? | Seven parts. One: the new skill writing-for-owner, text only: the reader, the level of each phase, the rule to read cold, when to draw, the four tests, and what an agent gives for each kind of message. Two: the message tool, one tool that a run talks through: it records the stage of the run in the record of the run, builds each message from the records and a fixed form, sends it through the command of Plannotator for scripts, and gives one line back; a free answer goes from a text file. Three: the question tool, which asks the four tests and keeps the parts of the context. Four: the findings tool, which takes the plain explanation of a finding and prints the explained file. Five: the pointers and the new steps in the skills that write to the owner. Six: the tree check and the reference docs, which hold the list of skills and the stage names. Seven: the specs. Where the tools of parts two, three and four live, and their commands, is settled at the refine after the Ledger/Capture system is released, because that system replaces the ledger tool. | agent |
| Does the tool of change 1 also send the review of a gate? | No, the review of a gate stays as it is | owner |
| In what form does the log of a run hold the stage? | A record type of its own, stage | agent |
| When does the tool send a message itself, and when does it print it? | It sends where the shell names the session, and prints elsewhere | agent |
| How does a session send a round again after a failed send? | It runs the same command again | agent |
| Does the tool hold a form for an action item? | No, an action item goes in a free message | agent |
| Can a session add a question to a round that is sent? | No, a later question goes in a new message | agent |
| Where do the tests of the message tool go? | The command line of context-send, with a stand-in program for Plannotator | agent |
| Where do the tests of the record type stage go? | The command line of context-record and the replay of the core, as for every type | agent |
| Where do the tests of the changed Inbox reader go? | The command line of context-inbox read on a copy of the fixture data folder, as today | agent |
| Which behaviours of change 1 does no seam catch? | Where a session talks and when it calls the tool, which are rules of skill text | agent |
| Which decisions of Architecture design get a decision record? | A tool sends every message of a run; The log of a run holds the stage | owner |
| Which terms of Architecture design go into the glossary? | Stage opener; Round; Free message | owner |
| What are the parts of change 1, the change message-tool? | Five parts: the command context-send, the record type stage, the Inbox reader, the text of the skills, and the specs with the reference docs | agent |
| What do the nine facts that changed their mark since the plan of change 1 mean for change 2? | Nothing new: the build of change 1 changed each of them as planned, and the draft of change 2 already waited for that tool | agent |
| What are the parts of change 2, the change writing-for-owner? | Six parts: the skill writing-for-owner, text only; the question record, which takes the four tests and their parts; the round, which prints a section for each explained question and the quick questions together; the send command, which gains what the level before settled in an opener, the checklist of a run cut into parts, and the cards that it withdraws; the skill list of the tree check; and the text of the skills with the specs and the reference docs | agent |
| Where do the tests of the four tests of a question go? | The command lines of context-record add question and of context-send ask, run on a temporary run folder. Catches: the refusal of a yes with no part, of a part whose test is no and of fewer than four answers, and that a question from before the change still passes the check. Misses: whether the yes and the no of the agent are honest. | agent |
| Where do the tests of the round with its sections go? | The command line of context-print cards, and the command line of context-send ask with the stand-in program for Plannotator. Catches: one section for each explained question, the quick questions together under one heading, the chat form of both, and the line that names the card that a question replaces. Misses: how the Inbox draws the message. | agent |
| Where do the tests of the opener, of the checklist of a cut run and of the withdrawn cards go? | The command line of context-send, on a temporary run folder with the stand-in program for Plannotator. Catches: the list of what the level before settled in an opener, the steps of a later part of a cut run, and that a card whose question was answered in the chat is withdrawn once. Misses: what Plannotator shows on a withdrawn card. | agent |
| How does a card of the Inbox whose question was answered in the chat leave the list of open cards? | The send command withdraws it at its next send: it names the card in the list of superseded questions of the message, so the card reads No longer applies and the thread no longer waits on it; the same holds for a question that was dropped, and a question that replaces an open one names it on a Replaces line of its block | agent |
| What does the checklist show in a run that is cut into several changes? | The phases and the slices of the part in work, and one step for each other part of the run: done for a part that ended, to do for a part to come. The events and the stage records from before the end of the part before count for no phase of the part in work | agent |
| How does the new skill reach an agent that is about to write to the owner? | By five roads: the inbox skill orders the load before the first message of a run; each of the four step commands names the skill at its start; the worker skill and the chief-of-staff skill name it, because both write to the owner; and the brief of the sub-agent that writes the guide of the result gate orders the load | agent |
| Which behaviours of change 2 does no seam catch? | The wording of the new skill and of each pointer to it, that a session loads the skill and writes at the level it sets, that an agent answers the four tests honestly, the proposal of parts above eight slices, the one home of the question which run, and the sentence of the result gate on the verify report. Each is text that an agent follows and is not proven by a test | agent |
| How does the drafter of a slice summary run? | A fresh sub-agent at the size medium, in the foreground, after the code commit and before the next slice | agent |
| What are the parts of change 3, the change build-verify-reports? | Four parts: the send command, the findings tool, the text of the skills with the brief of the drafter, and the specs with the reference docs | agent |
| Which messages of change 3 get a word of their own in the send command? | Only the message of a finished slice; a verify pass, a fix round and the hand-over go with say and an attached file, in a form of the skill on writing | agent |
| Where do the tests of the slice diagram and of the message of a finished slice go? | The command line of context-send, on a temporary run folder and change folder, with the stand-in program for Plannotator, as its tests do today | agent |
| Which seam catches that the explained file shows code lines only from files of the repo? | The command line of the findings tool: a record whose place names a path outside the repo prints with its explanation and with no code line | agent |
| Which behaviours of change 3 does no seam catch? | What a session sends and when: the quiet build, the drafter after each code commit, the summary file on the next commit, the messages of verify and the hand-over | agent |
| What does the drafter of a slice summary read, and who writes the file? | It reads the commits of the slice, its block of the design and its lines of the build record, and it writes the file slices/S<n>.md itself | agent |
| Where is the explained file of a pass kept? | In no commit: the findings tool prints it from the records and from git whenever it is asked, and the session keeps the print in the run folder to attach it | agent |
| What path does the summary file of a slice take, and which commit carries it? | slices/S<n>.md in the change folder, carried by the next commit of the build: the first commit of the next slice; after the last slice, the docs commit, or the commit of the build report when no doc changed | agent |

### Where do the rules on how to write to the owner live?

> In a separate skill for style and communication

**Why:** The owner's words: I don't think the skills should say that. That should be a separate User or Style or other skill, meant to instruct on how to write messages and communicate with the user in the thread.

**Not chosen:**

- In the inbox skill and the phase skills: The rules on writing are spread over the phase skills

---

### Does a tool hold the new rules on diagrams and questions, or do words in the skill hold them alone?

> A tool draws the diagrams, and the question tool asks the four tests

**Why:** recommendation: The question tool refuses a question with no background today, and agents keep that rule; the rule on where a run talks stands only in words, and agents miss it. From the code of the question tool and from this thread.

**Not chosen:**

- Words only, in the new skill: A rule in words fades, as the rule that reports go to the thread did
- A tool draws the two diagrams; the four tests stay words: Nothing checks that a question got its context

---

### Who writes the plain explanation of a finding of verify?

> The reader that found it, into its record

**Why:** recommendation: The reader knows the finding best at the moment it writes the record, and a tool that needs the explanation cannot be skipped. My judgement, not researched.

**Not chosen:**

- A fresh sub-agent, after the pass: One more sub-agent per pass, and it explains what it did not find
- The session: It spends the context of the session, and it has only the one-sentence records

---

### What is the name of the new skill on how to write to you?

> writing-for-owner

**Why:** recommendation: A line that says to load writing-for-owner tells the agent why. My judgement, not researched.

**Not chosen:**

- style: In a coding plugin it reads as code style
- explaining: The build is quiet, so part of the skill is about not explaining

---

### Where do the forms of the new messages live?

> In the new skill writing-for-owner, one form per kind of message; the inbox skill keeps where a message goes and the question card, and each step skill points to the new skill

**Why:** That should be a separate User or Style or other skill, meant to instruct on how to write messages and communicate with the user in the thread.

**Not chosen:**

- In the inbox skill, in a new file beside its SKILL.md: The owner ruled it out: the phase skills and the inbox skill hold no writing rule

---

### Where do the tests of the text parts go?

> No test seam for the wording: the new skill and the pointers in the other skills are text that an agent follows, and the suite holds no word test. The tree check holds the list of skill folders and every link between skill files.

**Why:** 

**Kept:** The new skill and the pointers are still text that an agent follows, whoever sends the messages.

**Not chosen:**

- A word test per rule: The plugin-release spec forbids a word test

---

### Where do the tests of the plain explanation of a finding go?

> The command line of findings.py, run on the change folder of a temporary git repo, as its tests do today. Catches: the refusal of a finding with no plain explanation, the printed file with the code lines of each place, a findings file from before the change that still reports. Misses: whether an explanation is good.

**Why:** maintainer/test_findings.py names the command line of the tool as its seam. Recommended: The command line of findings.py, run on the change folder of a temporary git repo, as its tests do today. Catches: the refusal of a finding with no plain explanation, the printed file with the code lines of each place, a findings file from before the change that still reports. Misses: whether an explanation is good.

**Kept:** The reader still writes the explanation into its record, and the tests of the findings tool still run it as a command.

**Not chosen:**

- Its functions, imported into the test: The tests of the findings tool run it as a command today

---

### Where do the tests of the list of skills and of the stage names go?

> The command line of the tree check on a copy of the repo, and the tests of the reference docs, as today. Catches: a missing or an extra skill folder, a broken link between skill files, a stage name of the message tool that differs from the reference docs. Misses: nothing of this part.

**Why:** maintainer/check_tree.py check 9 holds the list of skill folders, and maintainer/test_reference_docs.py holds the stage names. Recommended: The command line of the tree check on a copy of the repo, and the tests of the reference docs, as today. Catches: a missing or an extra skill folder, a broken link between skill files, a stage name of the message tool that differs from the reference docs. Misses: nothing of this part.

**Kept:** A new skill folder still fails the tree check until its list grows, and the stage names still need one test against the reference docs.

**Not chosen:**

- No test: the list is read by eye: The tree check counts the skill folders today, so a new folder fails it until the list changes

---

### Which behaviours of the owner's answers does no seam catch?

> That a session sends each message at its moment and in its place: the stage opener, the slice summary with its diagram, the quiet build, the answer in the chat, the checklist that keeps each slice, the proposal of parts above eight slices, and the level of explanation. Each is a rule in words and is not proven by a test, because no seam reaches what a session sends. The tools prove what they print and what they refuse.

**Why:** 

**Not chosen:**

- A fixture run that sends messages: It needs a live model and an Inbox, and the suite has neither

---

### Is every message of a run sent by the tool?

> Yes: every message, and a free answer goes from a text file that the agent writes

**Why:** recommendation: One way to talk is easier for an agent to keep than a rule with an exception. My judgement, not researched.

**Not chosen:**

- Only the messages with a fixed form; a free answer is sent by hand: Two ways to talk, and the second one skips the tool

---

### How does the tool know the stage of a run?

> run.yaml holds the phase and the stage: the agent records each stage as it starts, with one short call, and the tool reads the stage and the one before it from there

**Why:** What about we store the phase and stage in run.yaml, so that the tool can infer what stage we are in and moving to so the diagram in for example build can be autogenerated. No tokens.

**Not chosen:**

- The agent names the phase and the stage in every call that draws or sends: The stage is typed again in every call, and nothing records it

---

### What are the parts of the change?

> Seven parts. One: the new skill writing-for-owner, text only: the reader, the level of each phase, the rule to read cold, when to draw, the four tests, and what an agent gives for each kind of message. Two: the message tool, one tool that a run talks through: it records the stage of the run in the record of the run, builds each message from the records and a fixed form, sends it through the command of Plannotator for scripts, and gives one line back; a free answer goes from a text file. Three: the question tool, which asks the four tests and keeps the parts of the context. Four: the findings tool, which takes the plain explanation of a finding and prints the explained file. Five: the pointers and the new steps in the skills that write to the owner. Six: the tree check and the reference docs, which hold the list of skills and the stage names. Seven: the specs. Where the tools of parts two, three and four live, and their commands, is settled at the refine after the Ledger/Capture system is released, because that system replaces the ledger tool.

**Why:** 

**Not chosen:**

- The tools print, and the session copies and sends: The owner ruled it out: every message of a run is sent by the tool

---

### Does the tool of change 1 also send the review of a gate?

> No, the review of a gate stays as it is

**Why:** 

**Not chosen:**

- Yes, change 1 sends it through the tool too: The tool cannot build the guide, so it saves few tokens, and the run Guided Review would change the same code again.

---

### In what form does the log of a run hold the stage?

> A record type of its own, stage

**Why:** A type is a data file, and the core holds no code for one type, so a new type touches no reader of the events. The record holds the phase, the name of the stage and the session; the stage of a run is its newest such record. The names are the 23 stage names that the spec of the workflow docs fixes.

**Not chosen:**

- A new kind of the record event: The capture hooks find the run of a session through the newest event, the resume print shows the newest event as the last event, and the check of a run in work reads that line; a stage event would change all three.
- A field of the started event: A step starts once and passes through several stages, so one started event cannot hold them.

---

### When does the tool send a message itself, and when does it print it?

> It sends where the shell names the session, and prints elsewhere

**Why:** The script command of Plannotator counts as the session only in a harness whose shell names it, Claude Code among them. Elsewhere, and with the switch of Plannotator off, the tool prints the body and its key, or the chat form, and the session sends or shows it as today.

**Not chosen:**

- It always sends: From a shell that names no session, as in Antigravity, the owner's reply finds no session; and with Plannotator off there is nothing to send to.
- It always prints, and the session sends: The session then types the send by hand again, which is the cost that the owner wants gone.

---

### How does a session send a round again after a failed send?

> It runs the same command again

**Why:** The key of a round is made from the ids of its questions, so the Inbox posts a round once. A failed send leaves the questions open and not sent, and the print of the cards stays as the way to see them and to send them by hand.

**Not chosen:**

- A resend option of the command: One more option that does what the plain call does, since the key of a round already makes a second send safe.

---

### Does the tool hold a form for an action item?

> No, an action item goes in a free message

**Why:** A park and a blocker are rare, and their words are thinking that only the agent can write. The tool sends the text file as it is, with the block in it.

**Not chosen:**

- Yes, a kind of its own with a record: The log holds no record type for an action item and the reader writes none for its Done, so it needs a new type, a new part of the reader and a new print.

---

### Can a session add a question to a round that is sent?

> No, a later question goes in a new message

**Why:** The owner settled that a round is one message. A question that comes up later is a round of its own.

**Not chosen:**

- Yes, the tool changes the sent message: The Inbox gives a session no action that changes a sent message, and a round that grows after the owner read it is easy to miss.

---

### Where do the tests of the message tool go?

> The command line of context-send, with a stand-in program for Plannotator

**Why:** The tests run the command on a temporary run folder. A variable of the environment names the command of Plannotator, as CONTEXT_GH names gh, and the tests name a small stand-in that records what it was given and answers as the script command does. Catches: the body of each kind, the key, the records written, the exit codes, the print with the switch off or with no session, and a failed send that leaves the questions not sent. Misses: how the Inbox draws the body, and that the owner's reply wakes the session. One test sends for real into the sandbox of Plannotator where it is installed, as the Inbox reader has today.

**Not chosen:**

- A real send into a sandbox of Plannotator, in every test: The suite must pass where Plannotator is not installed, and the checks of the host install none.
- The functions inside the command: They miss the exit codes and the records that a session relies on.

---

### Where do the tests of the record type stage go?

> The command line of context-record and the replay of the core, as for every type

**Why:** A type is a data file that the core loads. The repo tests each type through context-record add and check and through the replay. Catches: a stage name that the phase does not hold, a missing field, and the newest stage of a run. Misses: nothing that a session relies on.

---

### Where do the tests of the changed Inbox reader go?

> The command line of context-inbox read on a copy of the fixture data folder, as today

**Why:** The reader has this seam already. Catches: that a card whose send the command recorded gets no second sent status, and that its answer is still written. Misses: the files of a newer Plannotator, as today.

---

### Which behaviours of change 1 does no seam catch?

> Where a session talks and when it calls the tool, which are rules of skill text

**Why:** Not proven by a test: that a report, a question or a gate goes only to the thread and the chat gets one line, that words typed in the chat are answered in the chat, that a worker is exempt, and that a session calls the tool at each stage. No seam reaches what a session sends, the suite holds no word test, and the readers of verify check the text against the specs.

---

### Which decisions of Architecture design get a decision record?

> A tool sends every message of a run; The log of a run holds the stage

**Note:** The owner gave no note.

**Not picked:**

- The review of a gate stays outside the tool

---

### Which terms of Architecture design go into the glossary?

> Stage opener; Round; Free message

**Note:** The owner gave no note.

---

### What are the parts of change 1, the change message-tool?

> Five parts: the command context-send, the record type stage, the Inbox reader, the text of the skills, and the specs with the reference docs

**Why:** The five parts stand as before, with one correction to part four: the start text of the compaction hook is no part of the change. That text tells a compacted session to read its thread, and it sends nothing, so no send of it moves to the command. The earlier record named it beside the skills that send by hand; the reader of the decisions in the first pass of verify found that the change leaves the hook untouched.

**Not chosen:**

- One part, the command alone: A send that the reader does not know gives a second sent status, and a command that no skill names is never run.

---

### What do the nine facts that changed their mark since the plan of change 1 mean for change 2?

> Nothing new: the build of change 1 changed each of them as planned, and the draft of change 2 already waited for that tool

**Why:** Each of the nine is a sentence about the tree before the send command existed, such as No command of the kit sends a message; the records that rest on them are records of change 1, which is shipped.

**Not chosen:**

- Ask the owner what each changed fact means: No decision of change 2 rests on one of them

---

### What are the parts of change 2, the change writing-for-owner?

> Six parts: the skill writing-for-owner, text only; the question record, which takes the four tests and their parts; the round, which prints a section for each explained question and the quick questions together; the send command, which gains what the level before settled in an opener, the checklist of a run cut into parts, and the cards that it withdraws; the skill list of the tree check; and the text of the skills with the specs and the reference docs

**Why:** The ledger tool that the draft named is gone, and the send command of change 1 writes and sends every question, so the four tests go into the record that it writes and the print that it shares with the cards print. The owner took the four things found during change 1 into this change, and two of them are behaviour of the send command.

**Not chosen:**

- A tool of its own for the four tests: The send command and the record command already write every question, so a second tool would write the same record

---

### Where do the tests of the four tests of a question go?

> The command lines of context-record add question and of context-send ask, run on a temporary run folder. Catches: the refusal of a yes with no part, of a part whose test is no and of fewer than four answers, and that a question from before the change still passes the check. Misses: whether the yes and the no of the agent are honest.

**Why:** The tests of both commands run them as commands on temporary run folders today (maintainer/test_context_record.py, maintainer/test_context_send.py), and the type file of the question holds the checks that both commands apply.

**Not chosen:**

- The functions of the core, imported into the test: The tests of the context commands run them as commands today

---

### Where do the tests of the round with its sections go?

> The command line of context-print cards, and the command line of context-send ask with the stand-in program for Plannotator. Catches: one section for each explained question, the quick questions together under one heading, the chat form of both, and the line that names the card that a question replaces. Misses: how the Inbox draws the message.

**Why:** One module builds the block of a question for both commands (skills/context/context_cards.py), and the tests of the send command name a stand-in for Plannotator through a variable of the environment.

**Not chosen:**

- The render functions, imported into the test: A test at the functions misses the order of a round, which the commands set

---

### Where do the tests of the opener, of the checklist of a cut run and of the withdrawn cards go?

> The command line of context-send, on a temporary run folder with the stand-in program for Plannotator. Catches: the list of what the level before settled in an opener, the steps of a later part of a cut run, and that a card whose question was answered in the chat is withdrawn once. Misses: what Plannotator shows on a withdrawn card.

**Why:** The tests of change 1 for the opener and the checklist go through that command line with that stand-in (maintainer/test_context_send.py), and the three behaviours are sends of the same command.

**Not chosen:**

- A live Inbox: The suite has no Inbox, and a test must not write to the thread of a person

---

### How does a card of the Inbox whose question was answered in the chat leave the list of open cards?

> The send command withdraws it at its next send: it names the card in the list of superseded questions of the message, so the card reads No longer applies and the thread no longer waits on it; the same holds for a question that was dropped, and a question that replaces an open one names it on a Replaces line of its block

**Why:** The guide of Plannotator gives two ways to close a card from a script, the list supersedes and a Replaces line, and it shows a card as answered only from the words of a reply of the person in the thread (plannotator inbox --help, the argument answered_in_reply). The owner asked for the fix as a part of this change.

**Not chosen:**

- A rule in words: the session withdraws the card by hand: A session forgets it, as this run showed, and a rule that a tool can hold is held by a tool
- The argument answered_in_reply: Plannotator takes it only for the words of a reply in the thread, and the answer stands in the chat

---

### What does the checklist show in a run that is cut into several changes?

> The phases and the slices of the part in work, and one step for each other part of the run: done for a part that ended, to do for a part to come. The events and the stage records from before the end of the part before count for no phase of the part in work

**Why:** The send command takes the state of each phase from every event of the log (skills/context/context-send.py, the function of the phase states), so the list of change 2 showed Build, Verify and Ship as done. The log names each part with its part event, and the end of a part is the ended event of its Ship.

**Not chosen:**

- Only the phases of the part in work: The owner would lose sight of the changes before and after it, which the hand-kept list of this run showed

---

### How does the new skill reach an agent that is about to write to the owner?

> By five roads: the inbox skill orders the load before the first message of a run; each of the four step commands names the skill at its start; the worker skill and the chief-of-staff skill name it, because both write to the owner; and the brief of the sub-agent that writes the guide of the result gate orders the load

**Why:** The worker and the chief of staff are role skills that came after the draft, and each answers the owner in a thread (skills/worker/SKILL.md, skills/chief-of-staff/SKILL.md). The guide writer of the result gate is the only sub-agent that sends to the owner, and nothing tells it how to word the guide (skills/owner-gate/RESULT-GATE.md). My judgement, not researched.

**Not chosen:**

- By the description of the skill alone: A session in the middle of a build does not match a description again, so the rules would be missing where they are needed

---

### Which behaviours of change 2 does no seam catch?

> The wording of the new skill and of each pointer to it, that a session loads the skill and writes at the level it sets, that an agent answers the four tests honestly, the proposal of parts above eight slices, the one home of the question which run, and the sentence of the result gate on the verify report. Each is text that an agent follows and is not proven by a test

**Why:** No seam reaches what a session writes, and the repo bans a test that searches prose (the spec plugin-release, The suite holds no word test).

**Not chosen:**

- A test that searches the skill files for the new sentences: The spec of the repo bans a word test

---

### How does the drafter of a slice summary run?

> A fresh sub-agent at the size medium, in the foreground, after the code commit and before the next slice

**Why:** Writers run in the foreground (skills/slice-build/SKILL.md:12 at aee3266, Start each writer in the foreground), and medium is Sonnet (skills/grilling/MODELS.md), as the owner picked. This record replaces the first one only to name the commit of the line it cites (verify finding F92).

**Not chosen:**

- In the background while the next slice starts: The session waits on writers in the foreground and may not see the drafter's result until the next slice ends

---

### What are the parts of change 3, the change build-verify-reports?

> Four parts: the send command, the findings tool, the text of the skills with the brief of the drafter, and the specs with the reference docs

**Why:** One: the send command context-send draws the slices, opens a build with them and sends the message of a finished slice. Two: the findings tool takes the plain explanation and prints the explained file. Three: the skills of the build, of verify and of Ship, the shared brief of the sub-agents of verify, the brief of the drafter, the table of model sizes, the forms of the skill on writing, the list of messages of the inbox skill and the line of the write stage on the summaries. Four: the specs that name the progress line, the record of a finding and the report of a pass, and the reference docs of the build, of verify and of the context commands. The facts read on 2026-12-21 name each place.

**Not chosen:**

- Two parts, the two programs alone: A command that no skill names is never run, and the quiet build and the messages of verify are rules of skill text

---

### Which messages of change 3 get a word of their own in the send command?

> Only the message of a finished slice; a verify pass, a fix round and the hand-over go with say and an attached file, in a form of the skill on writing

**Why:** The owner's answer: a tool draws the diagrams. The message of a finished slice has something for a tool to do: check the limits of the summary, draw the slices and write the progress line. The other three have a text and one attached file, and say sends both today (skills/context/context-send.py:773). Every message still goes out through the send command.

**Not chosen:**

- Three new words, as the draft of December had them: a finished slice, a verify pass and a hand-over: A word for a pass and one for the hand-over would only pass a text and a file on, which say does today, and the send command would have to call the findings tool of another skill

---

### Where do the tests of the slice diagram and of the message of a finished slice go?

> The command line of context-send, on a temporary run folder and change folder, with the stand-in program for Plannotator, as its tests do today

**Why:** Catches: the slices drawn with the finished ones marked, the opener of a build that draws the slices, the refusal of a summary that breaks a limit, and the body and the attached file of the message that goes out. Misses: how the Inbox draws the message, and whether a summary is good. The stand-in program records each call (maintainer/fixtures/context/send/plannotator).

**Not chosen:**

- The functions that draw and count, called from a test: It misses that the message that goes out holds the diagram, the summary and the progress line

---

### Which seam catches that the explained file shows code lines only from files of the repo?

> The command line of the findings tool: a record whose place names a path outside the repo prints with its explanation and with no code line

**Why:** The gap check of the seam map: the mark on security had no scenario at the seam of the findings tool. The tests of that tool already run its command line on the change folder of a temporary git repo (maintainer/test_findings.py:141), so one more scenario closes the gap.

**Not chosen:**

- No test: a rule in words in the tool's own comments: The behaviour is marked as critical for security, and a critical behaviour gets a test

---

### Which behaviours of change 3 does no seam catch?

> What a session sends and when: the quiet build, the drafter after each code commit, the summary file on the next commit, the messages of verify and the hand-over

**Why:** The owner's answer for the whole run: no seam reaches what a session sends, so each is a rule in words and is not proven by a test. The two programs prove what they print and what they refuse.

**Not chosen:**

- A fixture run that sends messages: It needs a live model and an Inbox, and the suite has neither

---

### What does the drafter of a slice summary read, and who writes the file?

> It reads the commits of the slice, its block of the design and its lines of the build record, and it writes the file slices/S<n>.md itself

**Why:** The owner's answers: a fresh sub-agent drafts the summary from the commits of the slice, and the summary names each departure of that slice. The block of the slice in design.md is the plan, and the record of the build holds the assumptions, bugs and disputed tests of each slice (skills/slice-build/CHECKS.md:60).

**Not chosen:**

- It returns the text, and the session writes the file: The session would hold and copy up to 250 words for each slice in its own context
- It reads the commits alone: A departure from the plan shows only against the plan, and the assumptions of the writers stand in the build record

---

### Where is the explained file of a pass kept?

> In no commit: the findings tool prints it from the records and from git whenever it is asked, and the session keeps the print in the run folder to attach it

**Why:** The records of a pass are committed in findings.yaml, and the code lines of a place come from a commit of the pass, so the print is the same each time. The run folder already holds the working files that no commit carries (skills/grilling/RUN.md, The run folder).

**Not chosen:**

- In the change folder, committed after each pass: One more commit for each pass, for a file that the tool prints again at any time from findings.yaml

---

### What path does the summary file of a slice take, and which commit carries it?

> slices/S<n>.md in the change folder, carried by the next commit of the build: the first commit of the next slice; after the last slice, the docs commit, or the commit of the build report when no doc changed

**Why:** Verify pass 1 (F13) found that the build skill puts the last summary on the docs commit, while this decision named the commit of the build report. The approved spec of the change already says the next commit, 'the docs commit or the commit of the build report', so this decision now says the same; the owner's rule, one file per slice on the next commit with a link in the build report, is kept.

**Not chosen:**

- The commit of the build report always carries the summary of the last slice: The docs commit comes first when a doc changed, so the summary would wait one commit longer than the rule of the next commit says
- An extra commit of its own after each code commit: One more commit per slice, against the owner's 'committed with the next commit'

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| How does design.md refer to the summaries? | The write stage adds one line to the Slices section of each new design.md: the summary of each slice stands in slices/S<n>.md after its build | agent |
| What does a caller of the findings tool add for the plain explanation? | add takes --plain <text> or --plain-file <path>: what is wrong and why it matters, in two to four sentences, for a junior developer who has not seen the code. A record of the kind finding needs one of the two, and the tool refuses the call without it, with exit 2. The other kinds may hold one. explain --change <name> --pass <n> prints the explained file of the pass in Markdown: for each finding a heading with its number and its check in plain words, the plain explanation, the place with the code lines around it at the last commit of the pass, what its route or its outcome means in plain words where the record holds one, and the exact record; then the leads, the items outside the change and the answered records, each with its plain explanation where it holds one. report prints as today. A record from before the change holds no plain explanation, and explain prints its one-sentence why in that place. | agent |
| How does a reader of verify learn how to write the plain explanation? | From its brief: the part that every reader brief shares gains the rule in three lines (who reads it, what it holds, how long it is), and a reader loads no further skill | agent |
| Which libraries does the change add? | None: the message tool uses the standard library of Python only, and the two other tools keep what they import today | agent |
| What does an agent do when the Inbox answers an explained round with the advice to be more succinct? | It keeps the forms of the skill, and the forms hold the length: at most three sentences on what a question is about, one shown block, one sentence on the cost and one per choice on what it leads to; a longer explanation goes into an attached file, and a message outside a round stays near 300 words | agent |
| What are the file names and the layout of the new text and code? | The new skill is the folder skills/writing-for-owner with SKILL.md, QUESTIONS.md and MESSAGES.md, text only. A slice summary is slices/S<n>.md in the change folder, and the brief of its drafter is a section of the briefs of the build. The folder of the message tool, the file of its stage names and the names of the test files are settled at the refine, because they depend on where the Ledger/Capture system puts the record of a run. | agent |
| What is the command called that sends? | One command, context-send, with a word for each kind | owner |
| What does a caller of context-send type, and what does it get? | Three words with few options: ask, stage and say; one line back for each record and each send | agent |
| What does a stage record hold, and where do the stage names live? | The name and the slice in the record; the names of each phase as data in the type file | agent |
| How does a send of the command reach the log so that the reader writes no second status? | The command writes the sent status with the card id as ref, and the reader skips a card whose question holds that ref | agent |
| Where does the command find the thread, the switch, the session and the command of Plannotator? | The thread from the log, the switch from the config files, the session and the command from the environment | agent |
| Which stages have an opener? | The four design levels of the Idea phase, the first stage of a build, the first stage of each pass of verify, and the first stage of ship | agent |
| Which files does change 1 add and move? | The command and one shared module beside the context commands, a type file, and a stand-in program under the fixtures | agent |
| Which libraries does change 1 add? | None | agent |
| When Plannotator refuses the checklist of a message, does the message still go out? | The message goes out with no checklist, and the command says so | owner |
| Two error cases that the plan does not name: do they stay as built? | Keep both as built, and write each into the spec | owner |
| How does the command name its session to Plannotator? | With the option --session and the value of CLAUDE_CODE_SESSION_ID on every call | agent |
| How does a session close the open item of a gate, now that the command sends its messages? | The word say takes the two fields as options | owner |
| What does context-send do when it cannot send? | With the switch off or no session it prints and exits 0; a failed send prints the chat form, names the cause and exits 1 | agent |
| What is the checklist that the command builds? | One step for each phase, and in the build one step for each slice, from the log and the task file | agent |
| How does the replay of the core give the stage of a run? | The type file of the stage holds a replay rule of the kind open that fills the list stages, and each reader takes the last record of it | agent |
| What does a round look like with explained questions and quick questions? | A question with at least one yes prints as a section: a heading with the question, then What this is about, the shown block, What a wrong pick costs and What each choice leads to (one line for each choice), each only when its test is yes, then the card of the question as today. The message of a round holds the words of --intro-file, then the sections in the order of the log, then the heading Quick questions with the cards of the questions with four no's; a round of quick questions alone has no heading and reads as today. The cards print and the chat form hold the same parts in the same order, and the key of a round does not change | agent |
| What does the opener of a design level say on what the level before settled? | At Architecture design, Program design, and Slices and tests the command adds two parts between the diagram and the text of --file: the heading Settled at <level before> with one line for each decision and each answered question of the scope of that level, written since the newest stage record Intake of the Idea phase (the first line of the question, then the pick or the answer), or the sentence that nothing new was settled there; and one fixed sentence on what this level settles. Past twelve lines the body holds the count, and the command writes the whole list to a file of the run folder and attaches it. With the switch off it prints the same parts and the text of --file under the line of the stage names. Product design, and the openers of build, verify and Ship, stay as they are | agent |
| How does the send command withdraw a card, and how does it do so only once? | Every message that the command sends names in its list supersedes the card of each question of the run that holds a status sent with a card of the thread, is settled by an answer that did not come from the Inbox or is dropped, and holds no status withdrawn. After a send that Plannotator took, the command writes one status withdrawn for each, which is a new state of the question type. A question that replaces an open question of the run holds a Replaces line with the card of that question in its block, the replaced question gets its status withdrawn, and the first-line check lets it keep the first line of the question that it replaces. When Plannotator refuses the message for that list (invalid_supersedes), the command sends it again with no list and says so in one line on standard error, as it does for a refused checklist | agent |
| How does the command build the checklist of a run that is cut into parts? | A run whose log holds a part event is a cut run. The phases and the stage records that count are those after the newest ended event of the step ship. Each part that ended is one step Part <n>: <name of the change>, done; each part to come is one step Part <n>, to do; the part in work keeps the steps of today (Idea, a step for each slice, Verify, Ship) between them, and its number is one more than the count of the parts that ended. When the list passes twelve steps, the parts that ended fold into one step and the parts to come into one step, before the folds of today. A run with no part event keeps the list of today | agent |
| What are the file names and the layout of change 2? | The new skill is the folder skills/writing-for-owner with SKILL.md (the reader, the level of each phase, when to draw, the length), QUESTIONS.md (the four tests and the part of each) and MESSAGES.md (one form for each kind of message of a run). The checks of the four tests stand in the type file of the question, which gets a new version; the section is built in skills/context/context_cards.py; the opener list, the checklist of a cut run and the withdrawn cards are built in skills/context/context-send.py. The tests go into the test files of those commands under maintainer/, and the fixtures under maintainer/fixtures/context/. The rule for a plan of more than eight slices stands in skills/grilling/CUT.md, the one home of the question which run in skills/grilling/RUN.md, and the sentence on the verify report in skills/owner-gate/RESULT-GATE.md | agent |
| Which libraries does change 2 add? | None | agent |
| What do the counts of skills become? | The folder skills/ holds twenty-five folders and the plugin eighteen method skills: the tree check, its test and its spec, the README, the credits file, the setup reference and the description of both plugin manifests change together, and the two counts that are already wrong (the failure message of the tree check and the context-log spec) are set right in the same slice | agent |
| Which sends of a run that reach the owner through other commands also get the four tests? | Only a question that a session writes with context-record add question or with context-send ask. The cards that context-print batch builds from the suggestions of the capture hook, and a question that the converter writes from an old ledger, hold no answers and print as plain cards | agent |
| Under which name does a caller give the part of the test new, now that the name about is taken? | Another name: the field and the option topic | agent |
| What does a caller of the question tool add for the four tests? | An item of the file of context-send ask holds tests, an object with the four keys new, shape, weight and fork, each yes or no, and one part for each yes: topic (a text) for new, shows_file (the path of a file with one fenced block, kept in the record as shows) for shape, cost (a text) for weight, and leads on each choice for fork. context-record add question takes the same as --test <key>=<yes\|no> four times, --topic, --shows-file, --cost, and --leads after a --choice. Both refuse, with exit 1 and nothing written: a question with fewer than the four answers or another key or value, a yes with no part, a part whose test is no, a file of shows that holds no fenced block or more than one, and a yes for fork on a card or on a text question, which have no choice to lead from. Each refusal names the test in words and the part that is missing. A question from before the change holds no answers and still passes the check of a log | agent |
| May a program other than the two commands still write a question with no answers to the four tests? | Keep it, and write it into the requirements | owner |
| How should the rerun test of the command's test file stop failing on its time limit? | Raise the limit to 600 seconds | owner |
| What does a caller of the send command type for the message of a finished slice? | context-send slice S<n> --run <run folder>: the command reads slices/S<n>.md of the change folder, checks it, draws the slices and sends the message | agent |
| What does the send command refuse in the summary of a slice? | More than 250 words of prose, a second diagram, a second snippet, a snippet of more than 15 lines, no line on departures, and a slice with an open task | agent |
| What does the explained file hold beyond what was settled in December? | The three first lines of the report, one line that names the checks with no finding, and the code lines of each place from the last commit of its pass | agent |
| What does the findings tool refuse about a plain explanation? | A finding with none, an empty one, one that repeats the one-sentence why word for word, both options at once, and a file that cannot be read | agent |
| Where does the new code of the send command live? | A new module context_slices.py beside the command: the read of the slices, their diagram and the checks of a summary; context-send.py gains the word slice | agent |
| Where does the text of the skills change for change 3? | In the files that hold each rule today; the brief of the drafter is a new section of BRIEFS.md, and the new forms of a message join MESSAGES.md | agent |
| What happens when the send command refuses the summary of a slice? | The drafter checks its own file with the print mode before it reports; a file still refused goes to a fresh drafter once, and after that to the owner as a question | agent |
| Which libraries does change 3 add? | None | agent |
| How does the send command draw the slices? | One Mermaid flowchart from left to right, a box for each slice with its number and name; finished slices marked done, the slice of the message marked current | agent |

### How does design.md refer to the summaries?

> The write stage adds one line to the Slices section of each new design.md: the summary of each slice stands in slices/S<n>.md after its build

**Why:** The owner asked for a reference in design.md; a line written at the plan keeps the plan unchanged during the build. Recommended: The write stage adds one line to the Slices section of each new design.md: the summary of each slice stands in slices/S<n>.md after its build

**Not chosen:**

- The build edits each slice block after the slice closes: The build would edit the plan, which the plan gate approved

---

### What does a caller of the findings tool add for the plain explanation?

> add takes --plain <text> or --plain-file <path>: what is wrong and why it matters, in two to four sentences, for a junior developer who has not seen the code. A record of the kind finding needs one of the two, and the tool refuses the call without it, with exit 2. The other kinds may hold one. explain --change <name> --pass <n> prints the explained file of the pass in Markdown: for each finding a heading with its number and its check in plain words, the plain explanation, the place with the code lines around it at the last commit of the pass, what its route or its outcome means in plain words where the record holds one, and the exact record; then the leads, the items outside the change and the answered records, each with its plain explanation where it holds one. report prints as today. A record from before the change holds no plain explanation, and explain prints its one-sentence why in that place.

**Why:** The owner picked that the reader writes the explanation into its record and that the findings tool prints the file; one text keeps the call small. My judgement on one field, not researched. Recommended: add takes --plain <text> or --plain-file <path>: what is wrong and why it matters, in two to four sentences, for a junior developer who has not seen the code. A record of the kind finding needs one of the two, and the tool refuses the call without it, with exit 2. The other kinds may hold one. explain --change <name> --pass <n> prints the explained file of the pass in Markdown: for each finding a heading with its number and its check in plain words, the plain explanation, the place with the code lines around it at the last commit of the pass, what its route or its outcome means in plain words where the record holds one, and the exact record; then the leads, the items outside the change and the answered records, each with its plain explanation where it holds one. report prints as today. A record from before the change holds no plain explanation, and explain prints its one-sentence why in that place.

**Not chosen:**

- Three fields: what is wrong, why it matters, what to do: Three more inputs for each finding, and the tool already knows what happens next from the route of the record

---

### How does a reader of verify learn how to write the plain explanation?

> From its brief: the part that every reader brief shares gains the rule in three lines (who reads it, what it holds, how long it is), and a reader loads no further skill

**Why:** skills/slice-build/READERS.md holds the part that every brief shares, and a reader writes one kind of text only. Recommended: From its brief: the part that every reader brief shares gains the rule in three lines (who reads it, what it holds, how long it is), and a reader loads no further skill

**Not chosen:**

- Each reader loads the skill writing-for-owner: A verify pass starts many readers, and each would spend its context on forms that it never uses

---

### Which libraries does the change add?

> None: the message tool uses the standard library of Python only, and the two other tools keep what they import today

**Why:** What the language gives comes first (skills/idea/LEVELS.md, The topic libraries). Recommended: None: the message tool uses the standard library of Python only, and the two other tools keep what they import today

**Kept:** Building and sending a message needs the standard library and the command of Plannotator only.

**Not chosen:**

- A Markdown library to count the prose words: A new dependency for a count that a few lines do: every line outside a fenced block

---

### What does an agent do when the Inbox answers an explained round with the advice to be more succinct?

> It keeps the forms of the skill, and the forms hold the length: at most three sentences on what a question is about, one shown block, one sentence on the cost and one per choice on what it leads to; a longer explanation goes into an attached file, and a message outside a round stays near 300 words

**Why:** The Inbox answered each explained round of this run with that advice, and the owner picked the section per question after seeing one. The limits per part are my judgement, not researched. Recommended: It keeps the forms of the skill, and the forms hold the length: at most three sentences on what a question is about, one shown block, one sentence on the cost and one per choice on what it leads to; a longer explanation goes into an attached file, and a message outside a round stays near 300 words

**Not chosen:**

- It cuts context until the advice stops: The owner asked for the context, and the advice of the Inbox comes after every explained round

---

### What are the file names and the layout of the new text and code?

> The new skill is the folder skills/writing-for-owner with SKILL.md, QUESTIONS.md and MESSAGES.md, text only. A slice summary is slices/S<n>.md in the change folder, and the brief of its drafter is a section of the briefs of the build. The folder of the message tool, the file of its stage names and the names of the test files are settled at the refine, because they depend on where the Ledger/Capture system puts the record of a run.

**Why:** 

**Not chosen:**

- Settle every file name now: The names would follow the ledger tool, which the Ledger/Capture system replaces

---

### What is the command called that sends?

> One command, context-send, with a word for each kind

**Why:** 

**Not chosen:**

- Three commands: context-ask, context-stage, context-say: Three files share one sender, and the reference grows by three commands.

---

### What does a caller of context-send type, and what does it get?

> Three words with few options: ask, stage and say; one line back for each record and each send

**Why:** context-send ask --run <run folder> [--file <JSON file> | --file -] [--intro-file <text file>] writes one question for each item of the file, then sends every open question that is not sent as one message. With no file it sends the open questions that wait, which is also the resend. context-send stage <stage name> --run <run folder> [--slice S<n>] [--file <text file>] records the stage and, where the phase has an opener for that stage, sends it: the diagram, then the words of the file. context-send say --run <run folder> --file <text file> sends the file as it is. Every word takes --reply-to <message id>, --attach <file> and --pull <ref>, each as often as needed, and --print, which writes the message to standard output and sends nothing. Each send goes to the thread of the run, carries the checklist that the command builds, and prints one line: the kind, the message id and the ids of the records. The command hides the block forms, the key, the diagram, the checklist, the call of Plannotator and the records of the send.

**Not chosen:**

- One word with a kind option and a JSON body for every kind: A caller would have to learn the body of each kind, which is the knowledge that the command is there to hide.

---

### What does a stage record hold, and where do the stage names live?

> The name and the slice in the record; the names of each phase as data in the type file

**Why:** The type file types/stage.yaml holds the fields name (required), slice (the slice that the stage works on, in the build) and session, and the stage names of each phase as a list that the command reads through the core. The phase is that of the envelope. The command refuses a name that the phase does not hold, because Intake is a stage of three phases and the type file can only list the names. A test compares the lists of the type file with the list of the reference docs, so one list cannot drift from the other. The resume print gains one line, the newest stage.

**Not chosen:**

- The names in the code of the command: The core and the prints could not check a stage record, and the list would stand apart from the type.

---

### How does a send of the command reach the log so that the reader writes no second status?

> The command writes the sent status with the card id as ref, and the reader skips a card whose question holds that ref

**Why:** Plannotator answers a send with the message id and the key of each question. The command writes one status sent for each question, by tool, with the source tool:context-send and the ref <message id>/<key>, and a status for a send that Plannotator names as a replay of an earlier one is written once. The reader today knows only its own sources, so it changes: a card whose question already holds a sent status with that card id gets no second one, and its answer is written as before.

**Not chosen:**

- The command writes its status with a source in the form of the reader: A record would claim to come from the Inbox when the command wrote it.
- The command writes nothing and runs the reader after the send: The reader reads the files of Plannotator, which a test with a stand-in program does not have.

---

### Where does the command find the thread, the switch, the session and the command of Plannotator?

> The thread from the log, the switch from the config files, the session and the command from the environment

**Why:** The thread is the newest thread event of the run; a run with none is refused with exit 1, because the first message of a thread stays with the session. The switch is global.plannotator of the config files, read as the autonomy print reads them. The shell names a session when CLAUDE_CODE_SESSION_ID is set. The command of Plannotator is the value of CONTEXT_PLANNOTATOR, split as a shell would and run with no shell, and plannotator when the variable is not set; the JSON of the send goes to it on standard input.

---

### Which stages have an opener?

> The four design levels of the Idea phase, the first stage of a build, the first stage of each pass of verify, and the first stage of ship

**Why:** The owner settled where a stage diagram opens: in the Idea phase at each design level, in verify at each pass, and once at the start of the build and of ship. The command holds that rule, so a session calls context-send stage at every stage and the command decides whether a message goes out. Every other stage is recorded and sends nothing.

---

### Which files does change 1 add and move?

> The command and one shared module beside the context commands, a type file, and a stand-in program under the fixtures

**Why:** skills/context/context-send.py is the command. The forms of the question blocks and their key move out of context-print.py into a module beside it, as context_key.py stands today, so that the card print and the command build a block in one place. skills/context/context_core/types/stage.yaml is the type. maintainer/test_context_send.py holds the tests, and maintainer/fixtures/context/send/ the stand-in program for Plannotator and its answers. No new skill folder is added, so the counts of the tree check stay.

---

### Which libraries does change 1 add?

> None

**Why:** The command uses what Python gives and the YAML library that the context commands already use.

---

### When Plannotator refuses the checklist of a message, does the message still go out?

> The message goes out with no checklist, and the command says so

**Why:** 

**Note:** Can you experiment and verify this?

**Not chosen:**

- The send fails: A session that Plannotator does not know can send nothing through the command. A round of questions is then shown in the chat and sent again later.

---

### Two error cases that the plan does not name: do they stay as built?

> Keep both as built, and write each into the spec

**Why:** 

**Not chosen:**

- Change one of them: A code change and a test for a rare case.

---

### How does the command name its session to Plannotator?

> With the option --session and the value of CLAUDE_CODE_SESSION_ID on every call

**Why:** An experiment of 2026-12-19 in a scratch Inbox of the real Plannotator, asked for by the owner: a call with steps is refused with validation_error agent_session when the call names no session; the variable CLAUDE_CODE_SESSION_ID alone names none; the option --session S and the variable PLANNOTATOR_SESSION_TAG=claude-code:S name the same session; a session that Plannotator never saw is accepted; the same message with no steps goes out. The steps action alone is refused in the same way, and it has no message to fall back to, so the update of the checklist at a stage needs a named session.

**Not chosen:**

- Leave it to the shell, which holds PLANNOTATOR_SESSION_TAG in a Claude Code session: A shell without that variable sends every message with no checklist, and a stage can update no checklist at all.

---

### How does a session close the open item of a gate, now that the command sends its messages?

> The word say takes the two fields as options

**Why:** 

**Not chosen:**

- That message stays with the session, as a fourth hand send: One more exception to the rule that the command sends every message, and the decision record must change to name it.

---

### What does context-send do when it cannot send?

> With the switch off or no session it prints and exits 0; a failed send prints the chat form, names the cause and exits 1

**Why:** As the earlier record, with three corrections from verify. The refusal of a path under the home folder holds for the blocks of a round of ask alone: the words before the cards, a free message and an opener are not checked, because only the text of a question goes into the decisions file of the repo. After a failed send only ask prints on standard output, the round in the chat form; say and stage print nothing there, and the cause stands on standard error. Exit 1 also covers a round that Plannotator took with an answer that names no card for a question, and a stage on a run with no started event, both kept on the owner's answer.

**Not chosen:**

- A failed send exits 0 with the chat form: A session would not notice that the Inbox is down and would go on as if the owner had the message.
- A failed send prints nothing and exits 1: Issue 78 asks for the chat form when the send fails, so that the question can still be asked.

---

### What is the checklist that the command builds?

> One step for each phase, and in the build one step for each slice, from the log and the task file

**Why:** As the earlier record, made exact by the second pass of verify. A message carries the whole list; a stage with no opener replaces the list with no message, on the owner's answer. A list that would pass twelve steps never folds the slices into one step Build: it folds Verify and Ship into one step, then each run of two or more done slices in a row into one step, with the progress line in the note of the last such step, then the open slices furthest ahead into one step. The slice in work and the open slice right after it each keep a step of their own. A list that Plannotator refuses, for its size or for any other fault of the list, never stops a message: the message goes again with no list and one line on standard error says so, on the owner's answer.

**Not chosen:**

- The session passes the steps: The session would type the list at every send, which is the cost that the command removes.

---

### How does the replay of the core give the stage of a run?

> The type file of the stage holds a replay rule of the kind open that fills the list stages, and each reader takes the last record of it

**Why:** The third pass of verify found that the plan names a replay rule for the stage and that the code has none: the resume print and the send command each search the log for the last stage record. A rule of the kind open with nothing that closes a record puts each stage record into a list in log order, so the core needs no new code, and both readers read one place.

**Not chosen:**

- A new kind of replay rule that keeps the newest record of a type: A new kind of rule in the core, with its checks, its reference text and its tests, for what an existing kind gives.
- No replay rule: the plan is reworded to say that each reader takes the last stage record of the log: The design, a spec scenario and a decision record that the owner ticked all name the replay; two readers would keep two copies of the same search.

---

### What does a round look like with explained questions and quick questions?

> A question with at least one yes prints as a section: a heading with the question, then What this is about, the shown block, What a wrong pick costs and What each choice leads to (one line for each choice), each only when its test is yes, then the card of the question as today. The message of a round holds the words of --intro-file, then the sections in the order of the log, then the heading Quick questions with the cards of the questions with four no's; a round of quick questions alone has no heading and reads as today. The cards print and the chat form hold the same parts in the same order, and the key of a round does not change

**Why:** The owner picked a section for each question and that quick questions stand together (the answers of 2026-12-17). One module builds the block for the cards print and for the send command (skills/context/context_cards.py), so the section is built there once.

**Not chosen:**

- The parts inside the card, as lines of the block: The Inbox draws a diagram in the body of a message, not inside a card

---

### What does the opener of a design level say on what the level before settled?

> At Architecture design, Program design, and Slices and tests the command adds two parts between the diagram and the text of --file: the heading Settled at <level before> with one line for each decision and each answered question of the scope of that level, written since the newest stage record Intake of the Idea phase (the first line of the question, then the pick or the answer), or the sentence that nothing new was settled there; and one fixed sentence on what this level settles. Past twelve lines the body holds the count, and the command writes the whole list to a file of the run folder and attaches it. With the switch off it prints the same parts and the text of --file under the line of the stage names. Product design, and the openers of build, verify and Ship, stay as they are

**Why:** The owner asked that an opener says what the last stage settled and what this one decides, and that the tool writes what it can with no words of the agent. The log holds each decision with its scope and its question in plain words. The count since Intake keeps the opener of a refine to what the refine settled. The text of --file is dropped with the switch off today (skills/context/context-send.py, the stage word).

**Not chosen:**

- The agent writes the list into the text of --file: It costs words of the agent at every level, and a session forgets it

---

### How does the send command withdraw a card, and how does it do so only once?

> Every message that the command sends names in its list supersedes the card of each question of the run that holds a status sent with a card of the thread, is settled by an answer that did not come from the Inbox or is dropped, and holds no status withdrawn. After a send that Plannotator took, the command writes one status withdrawn for each, which is a new state of the question type. A question that replaces an open question of the run holds a Replaces line with the card of that question in its block, the replaced question gets its status withdrawn, and the first-line check lets it keep the first line of the question that it replaces. When Plannotator refuses the message for that list (invalid_supersedes), the command sends it again with no list and says so in one line on standard error, as it does for a refused checklist

**Why:** Plannotator leaves a named question that is no longer open as it is, and refuses a message whose list names no question of the thread (plannotator inbox --help, the argument supersedes). The log tells a chat answer from an Inbox answer by its source (skills/context/context-inbox.py writes the source inbox:). In this run a replacing question was refused for its first line and left its old card open.

**Not chosen:**

- A read of the Inbox before each send to see which cards are open: The command sends and never reads the Inbox; the reader does that

---

### How does the command build the checklist of a run that is cut into parts?

> A run whose log holds a part event is a cut run. The phases and the stage records that count are those after the newest ended event of the step ship. Each part that ended is one step Part <n>: <name of the change>, done; each part to come is one step Part <n>, to do; the part in work keeps the steps of today (Idea, a step for each slice, Verify, Ship) between them, and its number is one more than the count of the parts that ended. When the list passes twelve steps, the parts that ended fold into one step and the parts to come into one step, before the folds of today. A run with no part event keeps the list of today

**Why:** The log names each part with its part event, with its number and the count of parts (skills/context/REFERENCE.md, the event record), and the rename event before it holds the name of the change. The hand-kept list of this run has that form, and the owner followed it.

**Not chosen:**

- A new event that marks the start of a part: The write stage already writes the part event, and a second event would have to be kept in step with it

---

### What are the file names and the layout of change 2?

> The new skill is the folder skills/writing-for-owner with SKILL.md (the reader, the level of each phase, when to draw, the length), QUESTIONS.md (the four tests and the part of each) and MESSAGES.md (one form for each kind of message of a run). The checks of the four tests stand in the type file of the question, which gets a new version; the section is built in skills/context/context_cards.py; the opener list, the checklist of a cut run and the withdrawn cards are built in skills/context/context-send.py. The tests go into the test files of those commands under maintainer/, and the fixtures under maintainer/fixtures/context/. The rule for a plan of more than eight slices stands in skills/grilling/CUT.md, the one home of the question which run in skills/grilling/RUN.md, and the sentence on the verify report in skills/owner-gate/RESULT-GATE.md

**Why:** Each rule goes where its neighbours stand today: the cut in the file of the cut, the pick of a run in the file of the run folder, which the idea skill already points to. The change adds no file of code.

**Not chosen:**

- A new module for the four tests: The type file already holds the checks of a question, and both commands read it

---

### Which libraries does change 2 add?

> None

**Why:** The checks, the section and the lists are text work on records that the core already reads; the standard library is enough.

**Not chosen:**

- A Markdown library to find the fenced block of a shows file: One fenced block is found with a few lines of code

---

### What do the counts of skills become?

> The folder skills/ holds twenty-five folders and the plugin eighteen method skills: the tree check, its test and its spec, the README, the credits file, the setup reference and the description of both plugin manifests change together, and the two counts that are already wrong (the failure message of the tree check and the context-log spec) are set right in the same slice

**Why:** The new skill is a reference skill, and the repo counts reference skills such as inbox and codebase-design as method skills (README.md, the table of the method skills). The tree check fails on a folder that its list does not name (maintainer/check_tree.py).

**Not chosen:**

- A role skill outside the count: Role skills are worker and chief-of-staff, which a start line names; this skill is loaded by other skills

---

### Which sends of a run that reach the owner through other commands also get the four tests?

> Only a question that a session writes with context-record add question or with context-send ask. The cards that context-print batch builds from the suggestions of the capture hook, and a question that the converter writes from an old ledger, hold no answers and print as plain cards

**Why:** The batch cards and the converted questions are built by a program from records, and no agent stands there to answer a test. A question with no answers reads as a question did before the change.

**Not chosen:**

- The batch cards answer the test new with yes and explain what a suggestion is: It is a change of the capture commands, which this change does not touch, and the owner now sees such a card only for a new suggestion

---

### Under which name does a caller give the part of the test new, now that the name about is taken?

> Another name: the field and the option topic

**Why:** A name of an option is no decision of the owner: it changes no scope and no behaviour that the owner chose. The other two choices change or bend a requirement of the record command.

**Not chosen:**

- Keep about, and let it mean the text on a question: A question can then no longer be linked to another record with --about, a requirement of the record command changes, and the record holds two different things under one name.
- Keep the field about, and give it only through a body file: A caller of add question must write a JSON file for a one-line text.

---

### What does a caller of the question tool add for the four tests?

> An item of the file of context-send ask holds tests, an object with the four keys new, shape, weight and fork, each yes or no, and one part for each yes: topic (a text) for new, shows_file (the path of a file with one fenced block, kept in the record as shows) for shape, cost (a text) for weight, and leads on each choice for fork. context-record add question takes the same as --test <key>=<yes|no> four times, --topic, --shows-file, --cost, and --leads after a --choice. Both refuse, with exit 1 and nothing written: a question with fewer than the four answers or another key or value, a yes with no part, a part whose test is no, a file of shows that holds no fenced block or more than one, and a yes for fork on a card or on a text question, which have no choice to lead from. Each refusal names the test in words and the part that is missing. A question from before the change holds no answers and still passes the check of a log

**Why:** The part of the test new was named about in the plan. The record command already has the option --about on every record, which links a record to other records, and its spec says that this option keeps its name. The test writer of slice 1 met the clash before any test was committed. The name topic is free among the options of the command and the fields of a question; everything else of the decision stands as it was.

**Not chosen:**

- The option --about means the text on a question: A question could no longer be linked with --about, a requirement of the record command would change, and one record would hold two things under one name
- The field about, given only through a body file: A caller of add question would write a JSON file for one line of text
- One field size with quick, standard or full: The owner chose four tests with a yes or a no over a size that the agent picks

---

### May a program other than the two commands still write a question with no answers to the four tests?

> Keep it, and write it into the requirements

**Why:** 

**Not chosen:**

- Make every writer give the four answers: The converter must invent four answers for every old question, and the fixtures change.

---

### How should the rerun test of the command's test file stop failing on its time limit?

> Raise the limit to 600 seconds

**Why:** Answered in the chat after the timing of the file before and after round 5

**Not chosen:**

- Run the file alone, after the other files: The suite gets about 2 minutes longer; the margin stays about 50 seconds
- Change nothing and rerun until it passes: The suite stays flaky

---

### What does a caller of the send command type for the message of a finished slice?

> context-send slice S<n> --run <run folder>: the command reads slices/S<n>.md of the change folder, checks it, draws the slices and sends the message

**Why:** A small interface: the caller names the run and the slice, and the command finds the change folder as it does for the checklist (skills/context/context-send.py:467). It prints one line, slice and the message id. With --print it prints the message and sends nothing, after the same checks, so a drafter can check its own file. With the switch of Plannotator off it prints the message for the chat. The message carries a key made from the run, the slice and the text of the summary, so a second run of the same command posts nothing twice, as a round does. Exit 0 sent or printed, 1 a refused summary or a failed send, 2 a wrong call.

**Not chosen:**

- The same word with a --file option that names any summary file: The path of the summary is settled, and a caller that names another file sends a summary that no commit will carry

---

### What does the send command refuse in the summary of a slice?

> More than 250 words of prose, a second diagram, a second snippet, a snippet of more than 15 lines, no line on departures, and a slice with an open task

**Why:** The owner's answers give the limits. Prose is every line outside a fenced block, and a word is a run of characters between spaces that holds a letter or a digit. A diagram is a block fenced as mermaid; a snippet is any other fenced block, and its lines are those between its fences. The line on departures starts with Departures: and says none when the slice kept to the plan. A slice whose section of tasks.md holds an open box is not finished. A missing summary file and a name that is no slice of the change are refused too. Each cause is one line on standard error with its count, the exit is 1, and nothing is sent.

**Not chosen:**

- Only a summary of more than 250 words: The owner set the limit of one diagram and one snippet of 15 lines too, and asked that each departure is named

---

### What does the explained file hold beyond what was settled in December?

> The three first lines of the report, one line that names the checks with no finding, and the code lines of each place from the last commit of its pass

**Why:** With the three first lines and the checks that ran, the explained file says all that the report says, so it can take its place for the owner. The code lines are the cited lines with three lines before and after, at most forty, each with its number, read from the commit that the pass ended at. A place whose path is absolute, leaves the repo or names no file at that commit prints one sentence in place of the lines. The fence of the block is longer than any fence in the lines.

**Not chosen:**

- The code lines from the files of the working tree: A later commit moves the lines, and the path of a record could then name a file outside the repo

---

### What does the findings tool refuse about a plain explanation?

> A finding with none, an empty one, one that repeats the one-sentence why word for word, both options at once, and a file that cannot be read

**Why:** Each is a refusal of the tool: exit 2, one line on standard error that starts with findings:, and nothing written (skills/slice-build/findings.py, Exit codes). A record of another kind may hold a plain explanation and needs none.

**Not chosen:**

- Only a finding with none: A caller in a hurry copies its why into the new option, and the explained file then explains nothing

---

### Where does the new code of the send command live?

> A new module context_slices.py beside the command: the read of the slices, their diagram and the checks of a summary; context-send.py gains the word slice

**Why:** The module context_cards.py is the pattern: it renders the block of a question for two callers. The read of the slices that the checklist uses today (skills/context/context-send.py:364) moves into the new module, so the checklist, the diagram and the word slice share one read. The tree check lists no file of the folder skills/context. The new code of the findings tool stays in findings.py.

**Not chosen:**

- All of it in context-send.py: That file holds 991 lines, and the debt log already names two of its functions as too long

---

### Where does the text of the skills change for change 3?

> In the files that hold each rule today; the brief of the drafter is a new section of BRIEFS.md, and the new forms of a message join MESSAGES.md

**Why:** The build: skills/slice-build/SKILL.md (the drafter and the word slice after the code commit, the summary file on the next commit, the opener), AFTER-LAST-SLICE.md (the hand-over), BRIEFS.md (the brief of the drafter) and NO-SPECS.md (a slice of text only). Verify: skills/verify/SKILL.md (the explained file and the message of a pass), READERS.md (the plain explanation in the part that every brief shares) and FIX-ROUND.md (the message of a round, and the plain explanation of a comment of the owner). Ship: skills/ship/SKILL.md and FAILURES.md. The result gate: skills/owner-gate/RESULT-GATE.md. The size of the drafter: skills/grilling/MODELS.md. The forms: skills/writing-for-owner/MESSAGES.md. The list of the messages of a run: skills/inbox/SKILL.md. The line on the summaries in a new design: skills/idea/WRITE.md.

**Not chosen:**

- A new file for the drafter and one for the messages of a build: Two more files for a few lines each, while each rule has a home today

---

### What happens when the send command refuses the summary of a slice?

> The drafter checks its own file with the print mode before it reports; a file still refused goes to a fresh drafter once, and after that to the owner as a question

**Why:** The owner's answer: a fresh sub-agent drafts the summary from the commits, not from the memory of a writer. The print mode sends nothing, so a sub-agent that runs it writes nothing to the owner. A second refusal is a failed step of the build, and a failed step that the session cannot settle goes to the owner (skills/slice-build/SKILL.md, When a step fails).

**Not chosen:**

- The session shortens the summary itself: The session would write the summary from its own memory of the slice, which the owner ruled out

---

### Which libraries does change 3 add?

> None

**Why:** The limits of a summary are counts of words and of fenced blocks, and the code lines of a place come from one git command; the standard library is enough, as for the send command and the findings tool today.

**Not chosen:**

- A Markdown library to count the prose of a summary: A new dependency for a count that a few lines of the standard library do

---

### How does the send command draw the slices?

> One Mermaid flowchart from left to right, a box for each slice with its number and name; finished slices marked done, the slice of the message marked current

**Why:** The owner's words: a diagram of the slices, and which slice finished. In the message of a finished slice that slice is marked as current in place of done, and the slices finished before it as done; the opener of a build marks only finished slices. The form and the colours are those of the diagram of the stages (skills/context/context-send.py:810). A slice is finished when every box of its section of tasks.md is ticked, as the checklist reads it. A change whose design has no Slices section gets no diagram: the opener of its build draws the stages as today.

**Not chosen:**

- The slice that the newest stage record names is marked as current: When a diagram is drawn, the newest stage record names a slice that is already finished, or no slice, so that mark would never show
- A list of lines with a tick at each finished slice: The owner asked for a diagram, and the checklist of the thread already is that list

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| When the cut gives many slices, does the Idea phase propose cutting the run into several changes? | Yes, above 8 slices: the session proposes parts, each a change with its own pull request, and the owner picks | owner |
| What is the cut of this change? | Eight slices. S1, the stage opener of an Idea level, is the tracer bullet: the new skill with the reader and the levels, the stages command of the message tool, the opener at each design level of the Idea phase, the pointer in the inbox skill, and the tree check with the new folder. S2, the explained question: the four tests in the question tool, with the file on questions in the new skill and the pointers of the grilling and inbox skills. S3, the stage openers of build, verify and ship. S4, where a run talks, and the plan of more than eight slices. S5, the slice progress diagram and the summary check of the message tool. S6, the quiet build: the summary step and its drafter, the start message, the hand-over and the checklist that keeps each slice. S7, the plain explanation of a finding in the findings tool, with the reader briefs. S8, the messages of a verify pass. | agent |
| How many changes does this run have, and where does the tool go? | Three changes, the tool first | owner |
| What does each change hold, now that the tool sends? | Three changes, in this order. Change 1, the tool: the stage opener of an Idea level as the tracer bullet (the stage record, the opener with its diagram built and sent by the tool, the pointer in the Idea phase); a round of questions sent by the tool, with the cards as they are today; a free answer through the tool, and where a run talks; the checklist from the recorded stage; the stage openers of build, verify and ship. Change 2, how agents write and ask: the new skill writing-for-owner; the context of a question by the four tests, with the section in the round; what the stage before settled, in the opener; the rule for a plan of more than eight slices. Change 3, the quiet build and the explained verify: the slice progress diagram and the message of a finished slice; the quiet build with the drafter of the summary; the plain explanation of a finding; the message of a verify pass; the form of the hand-over. The refine makes each cut final. | agent |
| What is the cut of change 1, the change message-tool? | Six slices, with issue 78 as the first two | agent |
| What must the docs learn from change 1? | The command and the stage record in the reference of the context commands and in the reference docs; the hand-sent round and the hand-made checklist leave them | agent |
| What is the cut of change 2, the change writing-for-owner? | Eight slices. S1, an explained question in a round, is the tracer bullet: a question with the four answers and a yes for the test new goes through context-send ask as a section above its card, and a question with fewer than four answers or a yes with no part is refused. S2, every part of a question: the shown block, the cost and what each choice leads to, the quick questions together, the chat form, and every option of context-record add question. S3, the folder of the new skill in the list of skills, with the counts of skills. S4, the text of the skill writing-for-owner: its rules, its file on questions, its file on messages and the five roads to it. S5, what the level before settled, in the opener of a design level. S6, the checklist of a run cut into parts. S7, the cards that the command withdraws, with the Replaces line and the first-line check. S8, three rules in words: a plan of more than eight slices, one home for the question which run, and the sentence of the result gate on the verify report | agent |
| What must the docs learn from change 2? | New: the reference of the context commands learns the four tests of a question with their parts and refusals, the list of an opener, the checklist of a cut run and the state withdrawn; the reference of the flow learns the skill on writing and the rule for a plan of more than eight slices. Changed: the sections of the reference of the flow on how the agent asks a question and on the stage opener, the glossary entry of the stage opener, the README table of the method skills, and each place that counts the skills. Retired and Removed: none | agent |
| What is the cut of change 3, the change build-verify-reports? | Seven slices: three on the message of a finished slice, the quiet build in text, two on the findings tool, and the explained verify in text | agent |
| What must the docs learn from change 3? | New: the summary of a slice with its drafter, the word slice, the plain explanation and the explained file. Changed: what a build and a verify pass send | agent |
| Which terms of change 3 go into the glossary? | Slice summary; Drafter; Slice diagram; Plain explanation; Explained file | owner |

### When the cut gives many slices, does the Idea phase propose cutting the run into several changes?

> Yes, above 8 slices: the session proposes parts, each a change with its own pull request, and the owner picks

**Why:** recommendation: 8 leaves room for a fix slice and two folded steps in the twelve of a checklist, and the tools to record the parts of a cut run exist (ledger.py part).

**Not chosen:**

- Yes, above 10 slices: A run of 10 fills the checklist with no room left
- Not in this run: a card for a later change: Large changes keep coming until then

---

### What is the cut of this change?

> Eight slices. S1, the stage opener of an Idea level, is the tracer bullet: the new skill with the reader and the levels, the stages command of the message tool, the opener at each design level of the Idea phase, the pointer in the inbox skill, and the tree check with the new folder. S2, the explained question: the four tests in the question tool, with the file on questions in the new skill and the pointers of the grilling and inbox skills. S3, the stage openers of build, verify and ship. S4, where a run talks, and the plan of more than eight slices. S5, the slice progress diagram and the summary check of the message tool. S6, the quiet build: the summary step and its drafter, the start message, the hand-over and the checklist that keeps each slice. S7, the plain explanation of a finding in the findings tool, with the reader briefs. S8, the messages of a verify pass.

**Why:** 

**Not chosen:**

- One slice per tool and one slice for all the text: One text slice across ten skills is too large to review, and no slice crosses every layer first

---

### How many changes does this run have, and where does the tool go?

> Three changes, the tool first

**Why:** recommendation: The forms are settled, so the tool can be designed for them and built first; my reason against a change of its own held only against building it last. My judgement, not researched.

**Not chosen:**

- Two changes, the tool inside the first: A first change of about seven slices that mixes a new tool, a new skill and the question tool
- Three changes, the tool last: The skills are written for copy and send by hand, and the third change rewrites them

---

### What does each change hold, now that the tool sends?

> Three changes, in this order. Change 1, the tool: the stage opener of an Idea level as the tracer bullet (the stage record, the opener with its diagram built and sent by the tool, the pointer in the Idea phase); a round of questions sent by the tool, with the cards as they are today; a free answer through the tool, and where a run talks; the checklist from the recorded stage; the stage openers of build, verify and ship. Change 2, how agents write and ask: the new skill writing-for-owner; the context of a question by the four tests, with the section in the round; what the stage before settled, in the opener; the rule for a plan of more than eight slices. Change 3, the quiet build and the explained verify: the slice progress diagram and the message of a finished slice; the quiet build with the drafter of the summary; the plain explanation of a finding; the message of a verify pass; the form of the hand-over. The refine makes each cut final.

**Why:** 

**Not chosen:**

- Keep the draft for two changes, with the tool inside the first: The owner picked three changes with the tool first

---

### What is the cut of change 1, the change message-tool?

> Six slices, with issue 78 as the first two

**Why:** S1, the tracer bullet: a round of one question sent by the command (context-send ask writes the question, sends one message through the command of Plannotator, records the send; the reader writes no second status; a second call posts nothing new; the skills that ask point to the command). S2: every kind of question and a round that cannot be sent (cards of several picks, free text, several questions in one message, the chat form with the switch off, the print where no session is named, a failed send, the resend); with S1 it meets issue 78. S3: a free message and where a run talks (context-send say; a report, a question or a gate goes to the thread and the chat gets one line; words typed in the chat are answered there; a worker is exempt). S4: the stage of a run and the opener of a design level (the record type, context-send stage, the diagram, the line of the resume print, the calls in the Idea phase). S5: the checklist from the recorded stage (built at every send; the slice of a stage in the build). S6: the openers of build, verify and ship (the calls in their skills, and the opener at each pass of verify). Each slice names a row of the seam map, and S1 crosses every layer: skill text, the command, the log, the command of Plannotator and the reader.

**Not chosen:**

- Five slices as drafted at the park, with the opener of a stage first: The opener needs the stage record, the diagram and the sender at once, so it is no smallest path; a round of one question crosses the same layers with less.

---

### What must the docs learn from change 1?

> The command and the stage record in the reference of the context commands and in the reference docs; the hand-sent round and the hand-made checklist leave them

**Why:** New: context-send with its three words, options and exit codes, the record type stage, the variable CONTEXT_PLANNOTATOR, the opener of a stage, and where a run talks. Changed: how the agent asks a question (search for context-print cards and send_message), the checklist of a build (search for Build: S), the count of the context commands (search for eight commands) and of the rules of the context skill. Retired: no name. Removed: no doc.

---

### What is the cut of change 2, the change writing-for-owner?

> Eight slices. S1, an explained question in a round, is the tracer bullet: a question with the four answers and a yes for the test new goes through context-send ask as a section above its card, and a question with fewer than four answers or a yes with no part is refused. S2, every part of a question: the shown block, the cost and what each choice leads to, the quick questions together, the chat form, and every option of context-record add question. S3, the folder of the new skill in the list of skills, with the counts of skills. S4, the text of the skill writing-for-owner: its rules, its file on questions, its file on messages and the five roads to it. S5, what the level before settled, in the opener of a design level. S6, the checklist of a run cut into parts. S7, the cards that the command withdraws, with the Replaces line and the first-line check. S8, three rules in words: a plan of more than eight slices, one home for the question which run, and the sentence of the result gate on the verify report

**Why:** The cut of seven slices held the folder of the new skill, the check of the list of skills and all the text of the skill in one slice. The check of the list has a test and the text has none, and a slice of text only is built with no tests commit, so the two are two slices: S3 changes the check with its test and adds the folder, and S4 writes the text. Eight slices is the limit that the owner set, and the limit asks for parts only above eight.

**Not chosen:**

- Seven slices, with the check of the list and the text of the skill in one slice: A slice with a test is built tests first, and its test writer would be asked for a test of each sentence of the skill, which the repo bans
- The text of the skill first and the check of the list after it: The check command of the repo fails on a folder under skills/ that its list does not name, so the slice of text could not be committed

---

### What must the docs learn from change 2?

> New: the reference of the context commands learns the four tests of a question with their parts and refusals, the list of an opener, the checklist of a cut run and the state withdrawn; the reference of the flow learns the skill on writing and the rule for a plan of more than eight slices. Changed: the sections of the reference of the flow on how the agent asks a question and on the stage opener, the glossary entry of the stage opener, the README table of the method skills, and each place that counts the skills. Retired and Removed: none

**Why:** The change adds fields and behaviour to two commands that the reference describes option by option, adds one skill that the README lists, and changes what two sections of the reference of the flow say. It renames nothing and removes nothing.

**Not chosen:**

- A page of its own in the reference for the skill on writing: The reference of the flow describes each skill in its section, and a skill is its own reference

---

### What is the cut of change 3, the change build-verify-reports?

> Seven slices: three on the message of a finished slice, the quiet build in text, two on the findings tool, and the explained verify in text

**Why:** S1, the summary of a finished slice goes out, is the tracer bullet of the build half: context-send slice reads the summary file of a slice and sends it with the progress line, and refuses a missing file, a name that is no slice and a slice with an open task. S2, the limits of a summary: the refusals for the words of prose, the diagram, the snippet and the line on departures. S3, the diagram of the slices: in the message of a finished slice and in the opener of a build, and none for a change with no Slices section. S4, the quiet build, text only: the drafter and its brief, the summary file on the next commit, no message at a tests commit, the hand-over, the size of the drafter and the forms of the messages. S5, the plain explanation of a finding: the two options, the refusals, and a findings file from before the change that still loads. S6, the explained file of a pass: the command explain with the code lines of each place, and no code line for a place outside the repo. S7, the explained verify, text only: the shared brief of the sub-agents of verify, the message of a pass and of a fix round, and Ship and the result gate. The two programs share no code, so no one slice crosses both: S1 crosses every layer of the send command, and S5 depends on no slice. Seven slices are below the limit of eight, so the change is not cut into parts.

**Not chosen:**

- The five draft slices of December: The draft joined code and skill text in one slice, and a slice of text only is built with no tests commit; it also held a word for the hand-over that Architecture design dropped

---

### What must the docs learn from change 3?

> New: the summary of a slice with its drafter, the word slice, the plain explanation and the explained file. Changed: what a build and a verify pass send

**Why:** New: the reference of the build learns the summary of a slice, its file and its drafter; the reference of the context commands and the reference of the flow learn the word slice and what it refuses; the reference of verify learns the plain explanation and the explained file. Changed: what a build sends when a slice closes and at its end, the opener of a build, what a verify pass and a fix round send, the record of a finding, and what Ship shows before the final review. Retired and Removed: none; the change renames nothing and removes no doc.

**Not chosen:**

- Nothing: the skills hold the rules: The reference docs describe the build, verify and the send command step by step, and each would then say what no longer holds

---

### Which terms of change 3 go into the glossary?

> Slice summary; Drafter; Slice diagram; Plain explanation; Explained file

**Note:** The owner gave no note.
