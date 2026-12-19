# Design: the message tool

## Context

See `proposal.md` for the reason of the change. The state today, as far as the design rests on it:

- A session asks a round in three steps: it writes each question with `context-record add question`, prints the round with `context-print cards`, and sends the printed body with the Inbox tool of its harness. `context-inbox read` later writes that the question was sent, and its answer.
- A session writes every other message by hand, checklist included.
- The script command of Plannotator, `plannotator inbox call`, sends a message from a shell. From the shell of a Claude Code session the call is that session, so the owner's reply comes back to it. `evidence/plannotator-script-command/help.md` holds its form.
- The log of a run holds the phase of the run, as the step of its newest `started` event. It holds nothing on the stage inside the phase.
- The tests of the reference docs pin the stage names of the four phases: eight in Idea, six in the build, five in verify and four in Ship.
- A record type is a data file, and the core holds no code for one type.

## Goals / Non-Goals

**Goals:**

- One call writes, sends and records a round, so that no step between them can be skipped.
- The agent states each fact once, and types no question block, no diagram and no checklist.
- The owner sees where a run is at the start of each design level, of a build, of each verify pass and of Ship.
- The command is tested with no Plannotator installed.

**Non-Goals:**

- The wording of a message, and the context of a question. An opener of this change holds the diagram and the words that the agent gives.
- A form for the message of a finished slice, of a verify pass or of a hand-over. They go as free messages until the change `build-verify-reports`.
- A command that decides what to ask or what to answer.
- The guided review of a gate, the first message of a thread and the sends of the debt skill.

## How a run talks

```mermaid
sequenceDiagram
  participant A as Agent
  participant S as context-send
  participant L as Log of the run
  participant P as Plannotator
  A->>S: ask, with the questions as data
  S->>L: write each question
  S->>P: one message: the blocks and the checklist
  P-->>S: the message id and a key for each question
  S->>L: write a status sent for each question
  S-->>A: one line
  Note over P,L: later, the Inbox reader writes each answer
```

`stage` and `say` take the same road. `stage` writes the stage record first, and sends only where the phase has an opener. `say` writes no record.

The opener of Architecture design holds this diagram:

```mermaid
flowchart LR
  A[Intake] --> B[Facts] --> C[Product design] --> D[Architecture design] --> E[Program design] --> F[Slices and tests] --> G[Write] --> H[Checks and gate]
  classDef done fill:#d5e8d4,stroke:#82b366
  classDef now fill:#ffe6cc,stroke:#d79b00,stroke-width:3px
  class A,B,C done
  class D now
```

## Decisions

The decisions of this change are in `decisions.md`.

## Risks / Trade-offs

- The agent does not read the message that went out, so a message that reads badly is seen only by the owner. → The option `--print` shows a message and sends nothing, and the one line that comes back names what was sent.
- The flow rests on the script command of Plannotator and on the form of its result, which the project does not control. → One test sends through the real `plannotator` where it is installed, and the stand-in program answers in the form of the evidence file.
- A session may forget to record a stage, and the diagram and the checklist then show the stage before. → The rule stands in each step skill, and the readers of verify check the text.
- In Antigravity the shell names no session, so the command prints and the session sends the body with its own tool. Nothing of this was tried from Antigravity. → The print path is tested, and the inbox skill says what a session does with the print.
- The checklist that the command builds holds no commit hash of a finished slice. → The message of a closed slice still names its commit.
- A failed send exits 1 and prints the chat form, so a session may show the question in the chat and never send the round again. → The inbox skill says that a round is sent again with the same command.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The send command | The command line of `context-send`, run on a temporary run folder, with a stand-in program for Plannotator that `CONTEXT_PLANNOTATOR` names | The body of each kind of message, the idempotency key, the checklist, the records written, the line printed, each exit code, the print with the switch off or with no session, and a failed send that leaves the questions not sent | How the Inbox draws the body, and that the owner's reply wakes the session | Plannotator, with a stand-in program; one test sends through the real `plannotator` into a scratch Inbox where it is installed |
| The stage record | The command lines of `context-record` and of `context-print resume`, the replay of the core, and the tests of the reference docs | A stage name that the phase does not hold, a missing field, the newest stage of a run, the line of the resume print, and a stage name that differs from the reference docs | Nothing that a session relies on | none |
| The Inbox reader | The command line of `context-inbox read` on a copy of the fixture data folder | A second status for a card whose send the command recorded, and a lost answer of such a card | The files of a newer Plannotator | Plannotator, with fixture copies of its files |
| The text of the skills | Not proven by a test | Nothing | No seam reaches what a session sends: that it calls the command at each stage, that a report goes only to the thread, and that words typed in the chat are answered in the chat, are rules of skill text. The suite holds no word test, and the readers of verify check the text against the specs | none |

## Interface sheet

Settled at Program design.

### The send command

The names that a caller uses:

```text
python3 <plugin root>/skills/context/context-send.py ask   --run <run folder> [--file <JSON file> | --file -] [--intro-file <text file>]
python3 <plugin root>/skills/context/context-send.py stage <stage name> --run <run folder> [--slice S<n>] [--file <text file>]
python3 <plugin root>/skills/context/context-send.py say   --run <run folder> --file <text file>
```

Every word also takes `--reply-to <message id>`, `--attach <file>` and `--pull <ref>`, each as often as needed, and `--print`.

What a caller must know:

- **An item of a round.** The file of `ask` is a JSON list. Each item is an object with the fields of a `question` record, under the names that the reference of the context commands gives them, such as `ask`, `background`, `kind`, `choice` (a list of objects with `label`, `pro`, `con` and `detail`), `recommended`, `recommended_picks`, `why`, `stakes`, `stopped`, `holds_up`, `scope` and `opened_by`. Every item is checked before one is written.
- **What `ask` sends.** Every open question of the run that has no status `sent`, the new ones and the ones that waited, as one message. With no `--file` it writes no question and sends what waits, which is also how a round is sent again. With nothing to send it prints nothing and exits 0.
- **What `stage` sends.** It always writes the `stage` record. It sends an opener only at Product design, Architecture design, Program design and Slices and tests of the Idea phase, at Intake of the build, at Mechanical checks of verify and at Final review of Ship. The phase is the step of the newest `started` event of the run.
- **What `say` sends.** The text of the file, unchanged. It writes no record. `--done <message id>/<key>` closes an open action item of the session in the thread and `--supersedes <message id>/<key>` withdraws an open question of the session; each may be given several times, and each reaches Plannotator as a list of the message.
- **The line it prints.** For each message sent, one line on standard output: the word, the message id, and the id of each record written. A stage with no opener prints the word and the id of the record.
- **Where the message goes.** To the thread of the newest `thread` event of the run. `--reply-to` names the message that it answers; with none, the message is a reply in that thread.
- **When it prints in place of a send.** With `global.plannotator` off: the message for the chat (a round in the lettered form, an opener as one line of stage names with the current one in square brackets, a free message as its text). With no `CLAUDE_CODE_SESSION_ID` in the environment, or with `--print`: the body of the Inbox message on standard output, and for a round the line `idempotency_key: <key>` on standard error. In each case the records of the call are written, and no status `sent`.
- **The checklist.** Every message that the command sends carries the whole checklist of the thread: one step for each phase, and from the first stage of a build one step `Build: S<n>` for each slice of the change folder `openspec/changes/<name of the run folder>/` of the current checkout. A checklist that would pass twelve steps never folds the slices into one step `Build`: it folds `Verify` and `Ship`, then each run of done slices in a row, then the open slices furthest ahead, and the open slice right after the slice in work keeps its step. A list that Plannotator refuses goes out as a message with no list, with one line on standard error. The spec of the command gives the state of each step.
- **The order.** The first message of a thread is sent by the session, which writes the `thread` event. Only then can the command send. A record is written before its send, so a failed send loses nothing.
- **The environment.** `CONTEXT_PLANNOTATOR` names the program that takes the place of `plannotator`, split into arguments as a shell would split it. `CLAUDE_CODE_SESSION_ID` says that the shell names a session.

| Exit | Cause |
| --- | --- |
| 0 | Sent, printed, or nothing waited. Also a message that went out with no checklist because Plannotator refused the list, and a stage whose update of the checklist was refused: standard error holds one line for each. |
| 1 | An item that the checks of a question refuse; a round whose blocks hold a path under the home folder; a run with no thread; a stage on a run with no `started` event; a round that Plannotator took with an answer that names no card for a question (sent, not recorded); a send that Plannotator refused or failed. After a failed send, standard error holds the code and the message of Plannotator, standard output holds the round in the chat form, and the questions stay written and not sent. |
| 2 | An unknown word, no run folder, a missing file, a file that is no JSON list, a stage name that the phase does not hold, or a slice that is not `S<n>`. |

What the part hides: the form of each block, the idempotency key, the Mermaid text of a diagram, the checklist and how it is read from the log and from the change folder, the call of the script command and the form of its result, and the write of each status.

How the part calls Plannotator, for the stand-in program of the tests: it runs `<program> inbox call --session <session> send_message -` as a list of arguments, with no shell, where `<session>` is the value of `CLAUDE_CODE_SESSION_ID`, and writes one JSON object on standard input with `body`, `reply_to`, and where they apply `idempotency_key`, `steps`, `attachments` and `pulls`. It reads one JSON value from standard output, with `message_id`, `questions` (each with `key` and `prompt`) and `replayed`. A failure is an exit code other than 0, with `<code>: <message>` on standard error and nothing on standard output. At a stage with no opener it runs `<program> inbox call --session <session> steps -` with one JSON object that holds `thread_id` and `steps`, and sends no message.

### The stage record

The names that a caller uses: the type file `skills/context/context_core/types/stage.yaml`, the command `context-record add stage --name <stage name> [--slice S<n>] [--session <id>] --run <run folder>`, and the line of a stage in `context-print resume`.

What a caller must know:

- The fields are `name` (required), `slice` and `session`. The phase is that of the envelope, as for every record.
- The type file holds the stage names of each phase. A record whose phase does not hold its name is refused with exit 1, as every refusal of `context-record add`.
- The stage of a run is its newest `stage` record. The replay of the core gives it: the state holds the list `stages`, the ids of the `stage` records in log order, and the record of the last id is the stage of the run. The resume print and the send command read the stage from that list. A run with none has an empty list and no stage, and the resume print then holds no line of a stage.
- A `stage` record is no `event`. Nothing that reads the newest event of a run changes.
- The stage names are those of the reference docs, and one test holds the two lists together.

What the part hides: the rule of the type file that ties a name to a phase, which is a rule of a general kind and no code for this type, and the replay rule that fills the list `stages`, a rule of the kind `open` that the core holds already, with nothing that closes a record.

### The Inbox reader

The names that a caller uses: `context-inbox read --run <run folder>`, as today.

What a caller must know:

- A `status` `sent` that names a question, with `<message id>/<key>` of a card in `ref`, counts for that card whoever wrote it. The reader writes no second one.
- The answer of such a card is written as for any other card.

What the part hides: how a card is matched to a question, and the source of each record that it writes.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- The command `context-send`: its three words, its options, the line it prints, its exit codes and the variable `CONTEXT_PLANNOTATOR`. In `docs/reference/README.md`, with the commands of the log.
- The record type `stage`, and the stage of a run. In `docs/reference/README.md` and in `docs/design/context-system.md`.
- The stage opener, and the stages that have one. In `docs/reference/idea.md`, `docs/reference/build.md`, `docs/reference/verify.md` and `docs/reference/ship.md`.
- Where a run talks: a report, a question or a gate goes only to the thread, the chat gets one line with the link, words typed in the chat are answered in the chat, and a worker session is exempt. In `docs/reference/README.md`, with How the agent asks a question.
- The three sends that stay with the session. In `docs/reference/README.md`, with How the agent asks a question.

### Changed

- How the agent asks a question: one call writes, sends and records a round. Search for `context-print cards` and `send_message`.
- The checklist of a build: the command builds it, a step of a slice follows the recorded stage and the ticked boxes, and it holds no commit hash. Search for `Build: S` and `checklist`.
- The count of the context commands and of the rules of the context skill. Search for `eight commands` and `eight rules`.

### Retired

none

### Removed

none

## Slices

### S1: A round of one question, sent by the command
Delivers: An unknown word; No run folder; A run with no thread; A round of one question; A second call posts nothing new; The thread and the key of a round; Shell characters in a question; The program is named by the environment; CI has no plannotator; A card that the send command recorded; A card that no one recorded; The tool of each harness; A round of questions; The thread is linked; An answer that names no card; The call names the session
Seam: The send command; The Inbox reader
May affect: maintainer/test_context_print.py, maintainer/test_context_card.py, maintainer/test_context_inbox.py, maintainer/test_skill_links.py, maintainer/test_tree_check_old_tool.py
Depends on: none
Done when: `context-send ask` with a file of one question of one pick writes the question, sends one message through the stand-in program and writes its status `sent`, and `context-inbox read` on a card with that status writes no second one.
Evidence: evidence/plannotator-script-command/help.md: the form of a call of the script command of Plannotator, of its result and of its errors, outside tool

### S2: Every kind of question, and a round that cannot be sent
Delivers: A round of three questions; A card of several picks; A text question; The words before the cards; An item that the checks refuse; A round that holds a home path; A file that does not parse; Plannotator refuses the send; The round is sent again; A replayed send is recorded once; A round with Plannotator off; The shell names no session; A round through the real plannotator; A built multi-choice card; The skills that ask
Seam: The send command
May affect: maintainer/test_context_print.py, maintainer/test_context_card.py, maintainer/test_skill_links.py, maintainer/test_idea_skill.py
Depends on: S1
Done when: a round of three questions of the three kinds goes out as one message, a refused send leaves all three written and not sent, and the same command with no file sends them under the same key.
Evidence: evidence/plannotator-script-command/help.md: the form of a call of the script command of Plannotator, of its result and of its errors, outside tool

### S3: A free message, and where a run talks
Delivers: A reply, an attachment and a pull request; The print option; A free message; A free message with an action item; A missing file; A free message with Plannotator off; The owner types in the chat; A report of a run; A worker session; Plannotator is off; The name question; A question typed in the chat; The skills that report; The list of the inbox skill; The review of a gate; A free message that closes an item
Seam: The send command
May affect: maintainer/test_skill_links.py, maintainer/test_tree_check_old_tool.py, maintainer/test_start_worker.py
Depends on: S1
Done when: `context-send say` sends the text of a file unchanged to the thread of the run, with the reply, the attachments and the pull requests of its options, and the inbox skill holds the rule of the thread and the chat with the three sends of the session.
Evidence: evidence/plannotator-script-command/help.md: the form of a call of the script command of Plannotator, of its result and of its errors, outside tool

### S4: The stage of a run, and the opener of a design level
Delivers: A design level opens; A stage with no opener; A name that the phase does not hold; Words after the diagram; An opener with Plannotator off; A stage record is written; A name that the phase does not hold is refused; The newest stage is the stage of the run; The stage names are those of the reference docs; A stage record after a started event; The stage of the run; A run with no stage; The send command; The skill names each rule; The prose files of the grill restate no form; The Idea skill names the call at each stage; A design level opens and stops nothing; A run with no started event
Seam: The send command; The stage record
May affect: maintainer/test_context_core.py, maintainer/test_context_record.py, maintainer/test_context_print.py, maintainer/test_reference_docs.py, maintainer/test_skill_links.py, maintainer/test_idea_skill.py
Depends on: S1
Done when: `context-send stage "Architecture design"` writes a `stage` record and sends an opener whose diagram marks Architecture design as current, `context-print resume` shows that stage, and one test holds the stage names of the type file to those of the reference docs.
Evidence: none

### S5: The checklist from the recorded stage
Delivers: A stage of a slice; A slice in another form; Before the build; The first stage of a build; A build of four slices; A build of eleven slices; A build of ten slices with none done; A build of fourteen slices with none done; No change folder; A change with four slices; No session types the checklist; Plannotator refuses the checklist of a message; A stage of a slice turns its step to in work; The update of the checklist is refused; A printed stage updates no checklist; Plannotator refuses a list for its size; The message is refused with and without the list; A refusal of another kind; Done slices after an open slice; The open slice after the slice in work
Seam: The send command
May affect: maintainer/test_skill_links.py, maintainer/test_tree_check_ship.py
Depends on: S4
Done when: every message that the command sends carries the checklist built from the log and from `tasks.md`, with one step for each slice in a build, and no skill tells a session to type the steps of the thread of a run.
Evidence: evidence/plannotator-script-command/help.md: the limits of the steps of a thread, outside tool

### S6: The openers of build, verify and ship
Delivers: The build opens; A pass of verify opens; Ship opens; The reference names each word and each exit code; The slice-build skill names the call at each stage; The checklist follows the slice; The verify skill names the call at each stage; A second pass opens; The ship skill names the call at each stage; Ship opens before the review
Seam: The send command
May affect: maintainer/test_skill_links.py, maintainer/test_tree_check_ship.py, maintainer/test_tree_check_rules.py
Depends on: S4, S5
Done when: `context-send stage` sends an opener at Intake of the build, at Mechanical checks of each verify pass and at Final review of Ship, and each of the three step skills names the call at each of its stages.
Evidence: none

### S7: The slice-build skill sets no step of the checklist
Delivers: the scenario No session types the checklist of S5, corrected: no sentence of the slice-build skill tells a session to set a step of the checklist
Seam: The text of the skills
May affect: maintainer/test_skill_links.py, maintainer/test_tree_check_old_tool.py
Depends on: S5
Done when: `skills/slice-build/SKILL.md` and `skills/slice-build/NO-SPECS.md` hold no sentence that tells a session to set or to update a step of the thread of a run, and each says that the send command builds the step of a slice from the recorded stage and the ticked boxes.
Evidence: none
