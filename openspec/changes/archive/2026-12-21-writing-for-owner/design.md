# Design

## Context

See `proposal.md`, Why, for the motivation. The state that shapes the design:

- Change 1 of this run gave the flow the command `context-send`, with the words `ask`, `stage` and `say`. It writes each question as a `question` record, builds each block with the module of the cards print, and sends every message with its checklist.
- A `question` record holds the ask, a background, the choices and a recommendation. The record command and the send command check it against one type file, so a check of a question stands in one place.
- The opener of a design level is a diagram of the stages and the text that the session gives it. It says nothing of what the level before settled.
- The checklist of the thread is built from every `started` and `ended` event of the log. A run that is cut into several changes keeps one log, so the second change shows the phases of the first as done.
- A card of the Inbox closes only when the owner answers it there. Plannotator can withdraw a card by its key, in the list `supersedes` of a message, and can mark a card as replaced by a line of the new block.
- The rules on how a message is worded stand in several skills: the background rule in the grilling skill, the length in the inbox skill, and nothing on the level of the reader or on diagrams.
- The repo holds no test that searches prose, by a rule of its own.

## Goals / Non-Goals

**Goals:**

- One skill that an agent loads before it writes to the owner, with a reader, a level for each phase and a rule on when to draw.
- A question whose context follows four tests, asked by the command, so that no agent picks a size by feel.
- An opener that says what was settled, built from the log with no words of the agent.
- A thread that agrees with the run: the checklist of a cut run, and the cards of questions that were settled outside the Inbox.

**Non-Goals:**

- The messages of a build and of a verify pass. They are the change `build-verify-reports`.
- A check of whether a message is well worded, or of whether an answer to a test is honest.
- A config key for the level of a phase.
- The cards that the capture commands build from the suggestions of the capture hook. They stay plain cards.

## How a question gets its context

```mermaid
flowchart TD
    Q["The agent has a question for the owner"] --> T1{"new: does it name something\nthe thread has not shown?"}
    T1 -- yes --> P1["Add: what the question is about"]
    T1 -- no --> T2
    P1 --> T2{"shape: a flow, a structure,\na before and an after?"}
    T2 -- yes --> P2["Add: one diagram or one snippet"]
    T2 -- no --> T3
    P2 --> T3{"weight: is a wrong pick hard to undo?"}
    T3 -- yes --> P3["Add: what a wrong pick costs"]
    T3 -- no --> T4
    P3 --> T4{"fork: do the choices lead\nto different work?"}
    T4 -- yes --> P4["Add: what each choice leads to"]
    T4 -- no --> S
    P4 --> S{"At least one yes?"}
    S -- yes --> E["An explained question:\na section above its card"]
    S -- no --> K["A quick question:\na plain card"]
```

The command refuses a question that does not answer all four tests, so the agent cannot skip them. A round is one message: the sections of the explained questions first, then the quick questions together.

## Decisions

See `decisions.md`.

## Risks / Trade-offs

- [An agent answers four times no to save work] → The file on questions of the new skill says what each test asks, with a case from this run in which a plain card named three things that the thread had not shown. No test catches a dishonest answer.
- [A card is withdrawn while the owner still wants to answer it] → The command withdraws a card only for a question that the log holds as answered from outside the Inbox, as dropped or as replaced, and writes a `withdrawn` status so that it happens once. The behaviour is marked as critical.
- [The part of the test `new` cannot carry the name `about`] → The record command has the option `--about` on every record, which links a record to other records and keeps its name. The part is the field `topic` and the option `--topic`.
- [Every caller of `context-send ask` and of `context-record add question` must give the four answers] → Both commands name the missing test on standard error. The slices that add the checks change the skills that name the commands in the same slice. A question that a log already holds is read as before.
- [The card of a question that was answered in the chat reads "No longer applies" and not "answered"] → Plannotator shows a card as answered only from words that the owner wrote in the thread. The message that withdraws the card is the next message of the run, which follows the answer.
- [The list of an opener holds terse lines] → Each line holds the first line of the question, which a session writes in plain words for the owner. Past twelve lines the list goes into an attached file.
- [Another active change, `runbook-road`, also changes the list of skill folders] → The change that merges second sets the count again. The tree check fails until the list is right, so the clash cannot pass unseen.
- [Between the third and the fourth slice the new skill holds only its opening] → No pointer leads to the skill before the fourth slice writes its rules.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The question record | The command lines of `context-record add question` and of `context-send ask`, run on a temporary run folder | Each refusal of the four tests with its exit code and its line on standard error, the body of the record that is written, and a question from before the change that still passes the check | Whether an answer to a test is honest | none |
| The round | The command lines of `context-print cards` and of `context-send ask`, with a stand-in program for Plannotator that `CONTEXT_PLANNOTATOR` names | The section of an explained question, the order of its parts, the heading of the quick questions, the order of a round, and the chat form | How the Inbox draws a section and its diagram | Plannotator, with a stand-in program |
| The send command | The command line of `context-send`, run on a temporary run folder, with a stand-in program for Plannotator that `CONTEXT_PLANNOTATOR` names | The list of an opener and its attached file, the print with the switch off, the checklist of a cut run, the list of withdrawn cards, each `withdrawn` status, the `Replaces:` line, and the second send after a refusal | How the Inbox shows a withdrawn or a replaced card | Plannotator, with a stand-in program |
| The skill list | The command line of `maintainer/check_tree.py --tree`, run on a copy of the repo tree | A folder under `skills/` that the list does not name, and a named folder that is missing | Nothing that a session relies on | none |
| The text of the skills | Not proven by a test | Nothing | No seam reaches what a session writes: the wording of the new skill and of each pointer to it, that a session loads the skill and writes at its level, that an agent answers the four tests honestly, the proposal of parts above eight slices, the one home of the question which run, and the sentence of the result gate on the verify report. The repo bans a test that searches prose. | none |

## Interface sheet

Settled at Program design.

### The question record

The names that a caller uses:

- `context-record add question` takes `--test <key>=<yes|no>` four times, with the keys `new`, `shape`, `weight` and `fork`; `--topic <text>`; `--shows-file <file>`; `--cost <text>`; and `--leads <text>` after a `--choice`.
- An item of the file of `context-send ask` holds `tests`, an object with the four keys, each `yes` or `no`; `topic`; `shows_file`; `cost`; and `leads` in an object of `choice`.
- The record holds `tests`, `topic`, `shows` (the fenced block of the file, with its fence), `cost`, and `leads` on a choice. It holds no path of the shows file.
- The status of a question takes one more state, `withdrawn`.

What a caller must know:

- All four answers are required, in both commands. A question with fewer, and a key or an answer that does not exist, is refused with exit 1.
- Each yes needs its part: `topic` for `new`, the shows file for `shape`, `cost` for `weight`, and `leads` on every choice for `fork`. A yes with no part, and a part whose test is no, is refused with exit 1.
- The shows file holds exactly one fenced block and nothing that the check reads beside it. A file with no block or with two is refused with exit 1. A path that names no file exits 2.
- `fork` is `yes` only on a question of one pick. On a question of the kind `multi` or `text` it is refused with exit 1.
- A refusal writes nothing, and names the test and the part on standard error. `context-send ask` names the item first, as `item <n>:`, and sends nothing.
- A question that a log holds from before the change, with no answer, passes `context-record check` and prints as a plain card.

What the part hides: where the checks stand, how the fenced block is found in the file, and the version of the type.

### The round

The names that a caller uses: `context-print cards --run <run folder> [--chat]` and `context-send ask`.

What a caller must know:

- A question with at least one yes is a section, in this form:

  ````text
  ### <first line of the question>

  **What this is about.** <topic>

  ```mermaid
  <the shown block>
  ```

  **What a wrong pick costs.** <cost>

  **What each choice leads to.**

  - **<label>:** <leads>

  :::question
  <the block of the question, as before the change>
  :::
  ````

- A part stands only when its test is yes, and the parts keep the order `new`, `shape`, `weight`, `fork`.
- The body of a round holds the words of `--intro-file`, then the sections in the order of the log, then the heading `### Quick questions` with the blocks of the questions that hold four answers of no or no answer, in the order of the log.
- A round with no section holds no heading and reads as before the change.
- The chat form, `--chat`, holds the same heading and parts above the lettered text of each question.
- A round is one message under one key, as before the change.

What the part hides: the module that builds a block, and how a round is joined.

### The send command

The names that a caller uses: `context-send stage "<stage name>" --run <run folder> [--file <text file>]`, `context-send ask` and `context-send say`, each as before the change. The change adds no option.

What a caller must know, of the opener:

- At `Architecture design`, `Program design`, and `Slices and tests`, the body holds the diagram, then the heading `### Settled at <level before>`, then one line for each decision and each answered question of the scope of that level (`product`, `architecture`, `program-design`) since the newest `stage` record `Intake` of the Idea phase, in the order of the log: `- <first line of the question>: <the pick or the answer, cut at 160 characters> (you)` for an answer of the owner, and `(the agent)` for a decision of the agent. A record that a later record replaced is left out. The picks of a card are joined with `; `.
- With no such record, the body holds the sentence `Nothing new was settled at <level before>.` in place of the heading and the list.
- Past twelve lines, the body holds the sentence `<n> decisions were settled at <level before>; the list is attached.`, and the message carries one attachment: the file `openers/<stage name in kebab form>.md` under the run folder, which holds the heading and every line.
- One fixed sentence follows: `Architecture design settles the parts of the change and the seam that the tests of each part go through.`, `Program design settles what a caller of each part types and gets: the interfaces, the errors, the libraries and the names.`, or `Slices and tests settles the cut of the change into slices, the tests of each slice and what the docs must learn.`
- The text of `--file` comes last.
- With `global.plannotator` off, standard output holds the line of the stage names, then the same list or sentence, the fixed sentence and the text of `--file`.
- The opener of Product design and the openers of the build, of verify and of Ship are as before the change. The line that the command prints is as before: `stage <message id> <record id>`.

What a caller must know, of the checklist:

- A run whose log holds a `part` event is a cut run. A part has ended when the log holds an `ended` event of the step `ship` for it.
- The list holds `Part <n>: <name of the change>`, done, for each part that ended; then the steps of the part in work, as before the change, built only from the events and the `stage` records after the newest such `ended` event; then `Part <n>`, to do, for each part to come.
- Past twelve steps, the parts that ended fold into `Parts <first> to <last>`, done, and the parts to come into one step of that form, to do, before any fold of the slices.
- A run with no `part` event has the list of before the change.

What a caller must know, of the withdrawn cards:

- Every message that the command sends, of each of the three words, names in `supersedes` the card of each question that holds a `status` `sent` with a card of the thread, holds no `status` `withdrawn`, and was either settled by an `answer` that did not come from the Inbox or dropped. The ids that a caller gives with `say --supersedes` are sent with them.
- A question whose `replaces` names a question with such a card holds the line `Replaces: <message id>/<key>` in its block. A replacing question may keep the first line of the open question that it replaces.
- After a send that Plannotator took, the command writes one `status` `withdrawn` for each such question, with the card in `ref`.
- When Plannotator refuses the message with `invalid_supersedes`, the command sends it again with no list, exits 0 when that send is taken, writes one line on standard error, and writes for each card a `status` `withdrawn` whose `ref` starts with `refused:`. No later send names the card.
- A print (`--print`, the switch off, or no session) withdraws nothing and writes no `withdrawn` status. An update of the checklist with no message withdraws nothing.
- The exit codes are as before the change: 0 for a message sent or printed, 1 for a refusal or a failed send, 2 for a wrong call or a missing file.

What the part hides: how the command reads the log for the list of an opener, how it counts the parts, and how it tells an answer of the Inbox from another.

### The skill list

The names that a caller uses: `python3 -I -B maintainer/check_tree.py` on the repo, and `--tree <folder>` on a copy.

What a caller must know: the check holds that `skills/` holds exactly twenty-five folders, `writing-for-owner` among them. A folder that the list does not name, and a named folder that is missing, fails the check with a line that names the folder as extra or as missing, and a non-zero exit code.

What the part hides: the lists of the check and its other checks.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- The four tests of a question, the part of each, the options `--test`, `--topic`, `--shows-file`, `--cost` and `--leads`, the fields of an item of a round and each refusal: `skills/context/REFERENCE.md`, in the sections of `add` and of `ask`.
- The list of what the level before settled in an opener, with the attached file past twelve lines: `skills/context/REFERENCE.md`, in the section of `stage`.
- The checklist of a run that is cut into parts: `skills/context/REFERENCE.md`, in the section of the checklist.
- The state `withdrawn` of a question, the list `supersedes` of a send and the `Replaces:` line: `skills/context/REFERENCE.md`, in the sections of the question record and of the send command.
- The skill `writing-for-owner`, what it holds and who loads it: `docs/reference/README.md`, and the table of the method skills in `README.md`.
- The rule for a plan of more than eight slices: `docs/reference/idea.md`.

### Changed

- How a question reaches the owner: an explained question is a section and quick questions stand together. Search for `How the agent asks a question`, `one block each` and `background`.
- What an opener holds. Search for `The stage opener` and `stage opener` in `docs/reference/README.md` and in `GLOSSARY.md`.
- The count of the skills. Search for `seventeen`, `Seventeen`, `twenty-four` and `eight skills under Local` in `README.md`, `skills/CREDITS.md`, `docs/reference/setup.md` and the two plugin manifests.

### Retired

none

### Removed

none

## Slices

### S1: An explained question in a round
Delivers: A yes with its part is written; A yes with no part is refused; Fewer than four answers are refused; A question from before the change passes the check; A question with a group of choices; A text question needs no choices; An item with no answers is refused; A question with one yes goes out as a section
Seam: The question record; The round
May affect: maintainer/test_context_send.py, maintainer/test_context_inbox.py, maintainer/test_context_record.py, maintainer/test_context_card.py, maintainer/test_context_capture.py, maintainer/test_context_propose.py, maintainer/test_context_print.py, maintainer/test_context_core.py, maintainer/test_reference_docs.py
Depends on: none
Done when: `context-send ask` sends a question with the four answers and a yes for `new` as a section above its card, and refuses an item with no answers and an item with a yes and no part, with nothing written.
Evidence: none

### S2: Every part of a question
Delivers: A test or an answer that does not exist is refused; A part whose test is no is refused; A shows file with no fenced block is refused; A shows file that does not exist; A yes for fork on a card is refused; The options of add question take the four tests; An item names its shows file; An item whose shows file does not exist; The cards print gives the section of an explained question; Quick questions stand together under one heading; A round of quick questions alone has no heading; The chat form of an explained question; Each yes adds its part to the section; The sections come first and the quick questions together
Seam: The question record; The round
May affect: maintainer/test_context_send.py, maintainer/test_context_record.py, maintainer/test_context_print.py, maintainer/test_context_card.py, maintainer/test_reference_docs.py
Depends on: S1
Done when: a round of one question with four answers of yes and two quick questions goes out as one message, with the four parts of the section above its card and the two quick questions under one heading, and the cards print gives the same body.
Evidence: none

### S3: The new skill in the list of skills
Delivers: The repo tree as it stands; A tree without the folder of the new skill
Seam: The skill list
May affect: maintainer/test_tree_check_ship.py, maintainer/test_tree_check_files.py, maintainer/test_tree_check_rules.py, maintainer/test_tree_check_size.py, maintainer/test_tree_check_old_tool.py, maintainer/test_skill_links.py
Depends on: none
Done when: the tree check passes on the repo with twenty-five folders under `skills/`, fails on a copy without `skills/writing-for-owner/`, and each place that counts the skills says twenty-five folders and eighteen method skills.
Evidence: none

### S4: The text of the skill on writing for the owner
Delivers: The skill names its reader; A message is written to be read cold; The Idea phase explains as much as verify; A flow in a message; The file on questions names each test and its part; A choice between keep and drop; A form opens with what the message is; A longer explanation goes into an attached file; The inbox skill orders the load; A step command names the skill; A worker and the chief of staff name the skill; The brief of the guide writer orders the load; The wording of a message stands in the other skill
Seam: The text of the skills
May affect: maintainer/test_skill_links.py, maintainer/test_tree_check_size.py, maintainer/test_tree_check_old_tool.py, maintainer/test_idea_skill.py
Depends on: S2, S3
Done when: `skills/writing-for-owner/` holds `SKILL.md`, `QUESTIONS.md` and `MESSAGES.md` with the rules of its spec, the five roads name the skill, and the inbox skill and the grilling skill hold no rule on the wording of a message beside their pointer to it.
Evidence: none

### S5: What the level before settled, in the opener
Delivers: The opener of Architecture design lists what Product design settled; What a line of the list holds; A level before that settled nothing new; A list past twelve lines goes into an attached file; An opener with Plannotator off prints the list and the words
Seam: The send command
May affect: maintainer/test_context_send.py, maintainer/test_reference_docs.py
Depends on: none
Done when: the opener of each design level after Product design holds the list of what the level before settled since the newest Intake of the Idea phase, or the sentence that nothing new was settled, and the sentence on what the level settles, with Plannotator on and off.
Evidence: none

### S6: The checklist of a run cut into parts
Delivers: A later part of a cut run; A run with no part event keeps its list; A cut run past twelve steps folds its parts
Seam: The send command
May affect: maintainer/test_context_send.py, maintainer/test_reference_docs.py
Depends on: none
Done when: a message in the second part of a run of three parts carries the step of the first part as done, the four steps of the part in work, and the step of the third part to do.
Evidence: none

### S7: The cards that the command withdraws
Delivers: A question answered in the chat; A dropped question; The ids of the caller go with the list; A printed message withdraws nothing; A card is withdrawn only once; An answer that came from the Inbox withdraws nothing; Plannotator refuses the list of withdrawn cards; The block of a replacing question; A question that replaces an open one keeps its first line
Seam: The send command; The question record
May affect: maintainer/test_context_send.py, maintainer/test_context_record.py, maintainer/test_context_core.py, maintainer/test_context_inbox.py, maintainer/test_reference_docs.py
Depends on: S1
Done when: the next message after a question was answered in the chat names its card in `supersedes` and the log holds one `withdrawn` status for it, a second message names it no more, and a replacing question with the same first line goes out with a `Replaces:` line.
Evidence: evidence/01-plannotator-supersedes/help.md: how Plannotator withdraws a card by its key, marks a card as replaced, and refuses a list that names no question of the thread, outside tool

### S8: Three rules in words
Delivers: A cut of nine slices; The owner keeps one change; A cut of eight slices; Several runs wait for the write stage; The report went to the thread; The report with Plannotator off
Seam: The text of the skills
May affect: maintainer/test_skill_links.py, maintainer/test_idea_skill.py, maintainer/test_tree_check_size.py
Depends on: S4
Done when: `skills/grilling/CUT.md` holds the rule for a cut of more than eight slices, `skills/grilling/RUN.md` holds the one home of the question which run and the idea skill points at it, and `skills/owner-gate/RESULT-GATE.md` says that the result gate starts when the report of the last pass is shown where a report goes.
Evidence: none
