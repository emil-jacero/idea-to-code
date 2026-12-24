# Idea to Code

Idea to Code is a way to take an idea to merged code with a coding agent. The owner decides, and
the agent does the work. The idea becomes an OpenSpec change, built in thin slices, one at a time.
Where a repo has specs, the tests are written from the spec first, and the code may not change
them. The flow follows Matt Pocock's method (grill, spec, vertical slices, tests first, review),
with OpenSpec changes in place of a spec and tickets. It is built on OpenSpec and on skills adapted
from Matt Pocock's AI Hero skills. Credit and licence duties:
[setup document](setup.md#credit-and-licence-duties).

> [!NOTE]
> **Status:** As of 2026-11-24, a toy trial ran the flow from the first question to verify, end to end. No
> real change has gone through the flow yet. A project's profile says which parts it has built.

## What the flow is

The flow takes one change from an idea to main in four phases:
[The phases and their stages](#the-phases-and-their-stages) lists them.

A *change* is one piece of work in one repo, kept as an OpenSpec change: a folder of files that
says what must be true. A *slice* is a thin, working piece of a change, built and closed on its
own. *Main* is the repo's main branch. A *road* is a way from an idea to main. The *path* is the
main road: four phases for one change in one repo with specs. The four phase documents tell the
path, the other roads are in [`other-roads.md`](other-roads.md), and the optional parts are in
[`optional-parts.md`](optional-parts.md)
([The reading map](#the-reading-map)).

![The four phases of the path from an idea to main, who acts at each, the side step that
the Idea phase may pause for, and the loops of build and verify.](../../diagrams/the-path.svg)

*Figure:* The path from an idea to main: four phases, the side step that the Idea phase may pause for,
and the two loops.

In a repo with OpenSpec, feature work is always delivered as a change: never as a plan alone, and
never as direct code. A bug fix or a chore may be work outside a change
([Work outside a change](other-roads.md#work-outside-a-change)).

**What the flow assumes.** A project that uses the flow has:

- git;
- a host with pull requests that squash-merges them;
- OpenSpec 2.x in each repo;
- a coding agent that loads skills and starts fresh sub-agents;
- a test command in each repo.

## Three levels: phase, stage and step

The flow has three levels:

- A *phase* is one of the four large parts of the flow: Idea, Build, Verify and Ship. Each phase
  has a document of its own.
- A *stage* is a part of a phase with one focus, for example the stage Tests first of the build.
  A phase document holds one section per stage, in order.
- A *step* is one action of a stage. A stage lists its steps as a numbered list.

Some skills call a phase a step, for example the field `step` of an `event` of the log. A *step command*
keeps its name: it starts a phase and ships with the kit ([The kit](setup.md#the-kit)).
The *side step* keeps its name too.

Placeholders such as "the test command" are filled in per repo ([The repo's own
files](setup.md#the-repos-own-files)) and planned in a project's *profile* ([The project's
profile](setup.md#the-projects-profile)).

## The phases and their stages

1. Idea: an idea goes in; a written change comes out, committed on its own branch, with a draft
   pull request.
   1. Intake
   2. Facts
   3. Product design
   4. Architecture design
   5. Program design
   6. Slices and tests
   7. Write
   8. Checks and gate
2. Build: the change folder goes in; every slice comes out closed, with its commits, and nothing
   is pushed.
   1. Intake
   2. Set-up
   3. Tests first
   4. Code
   5. Whole suite and docs
   6. Report and hand-off
3. Verify: the built change goes in; a verified change comes out.
   1. Intake
   2. Mechanical checks
   3. Reading checks
   4. Report and verdict
   5. Fix round (only when a finding is open, as [Stage 4](verify.md#stage-4-report-and-verdict) says)
4. Ship, started by `/idea-to-code:ship <change>`: the verified change goes in; the draft pull
   request comes out marked ready, to be squash-merged to main. The order is final review, push,
   checks, archive, ready.
   1. Final review
   2. Push and checks
   3. Archive
   4. Ready and merge

Each phase has a step command, so the plugin has four step commands: `/idea-to-code:idea`,
`/idea-to-code:build`, `/idea-to-code:verify` and `/idea-to-code:ship`.

Every other stage always runs. The Idea phase may run side work, which settles an open
assumption. Side work is a branch from a level, no stage and no fifth phase. The build loops while slices are left. Verify
loops for the fix round: up to three rounds, each followed by a new pass. Ship loops back to verify
when the final review, a check of the host or a merge with the default branch finds something to fix.

## Who does what

The owner decides. The agent finds the facts and does the work.

The *autonomy* of a run is `step` (the owner starts each step), `run` (the agent goes on to the
draft pull request marked ready) or `chief` (a worker runs each run). It comes from the owner's words, a new Inbox
thread, `global.autonomy` in `i2c.yaml`, or `step`:
[`AUTONOMY.md`](../../skills/grilling/AUTONOMY.md).

The *owner* is the person who decides: the owner answers every question, and approves what the
flow leaves to the owner. The *agent* is the coding agent that does the work. In the path figure,
a solid `OWNER` chip marks a routine owner phase (Idea, Ship); a dashed
`OWNER` chip marks conditional involvement (gates when criteria hold, phase start, or exception
stops).

The agent looks up every fact in the repo, the tools or the docs, and checks it at its source or
by running it. A code comment is not a source. The agent never asks the owner for a fact that it
can look up.

An *owner decision* is a choice of one of five kinds:

- scope;
- a public contract;
- a breaking change;
- a security trade-off;
- a new dependency.

The agent works as one session and many sub-agents. The *session* is the conversation that the
owner talks to. In the checks of a verify pass it runs no check itself: it starts the sub-agents that run them. Elsewhere, the fix round of verify included, it runs the checks. It makes every commit and asks the owner each question. A
*sub-agent* is a fresh agent that the session starts for one job. It gets its whole task in one
brief.
Sub-agent sizes: `small`, `medium`, `large` ([`MODELS.md`](../../skills/grilling/MODELS.md)). The table of sizes sorts the roles by five types of task, and each type has one size: gather facts and run and compare run at `small`, write to a plan at `medium`, design and judge at `large`. The reader of a library check is the one exception: it stands under judge and runs at `medium`, because it judges facts about a library and not the work of a writer.

A sub-agent, or a run with nobody to answer, never asks the owner. For an owner decision, it hands
the question back, drafted in the question form
([How the agent asks a question](#how-the-agent-asks-a-question)). The session asks the owner,
and a fresh sub-agent of that role goes on with it. A writer of a build also hands back a design
flaw in the plan: it is no owner decision and never an assumption, and the build stops for a
refine. Every other choice the sub-agent
makes itself, and lists as an assumption with the question it answered. It invents no owner
answer.

![An owner decision goes from the sub-agent back to the session, which asks the owner, and every
other choice the sub-agent makes itself and lists as an assumption, apart from a design flaw, which it
hands back too.](../../diagrams/owner-decision.svg)

*Figure:* A sub-agent hands back an owner decision, and makes every other choice itself.

A sub-agent commits nothing, ticks no task box and starts no other agent.

At `run`, apart from the moments that stop for the owner, the agent works alone: it writes the
change folder, pushes the plan, builds, verifies, ships (final review, push and checks, archive, and the draft marked ready), and merges when
the merge rule lets it.

## How the agent asks a question

Every question to the owner uses the *question form*: one question per message in chat, or, with Plannotator on, one Inbox
message per round ([inbox skill](../../skills/inbox/SKILL.md)). Four exceptions: a quiz or exercise question of a teaching skill keeps that skill's own form; the question of tidy in the debt skill has one box for each proposed close and takes several picks; the two cards of the Idea phase, the ADR card and the glossary card ([Glossary and decision records](idea.md#glossary-and-decision-records)), are multi-choice questions with one box for each term or decision and a last box `None of these`; and the questions on the gaps of the test strategy
document go together in one message, in the chat too ([The gaps of the test strategy document](idea.md#the-gaps-of-the-test-strategy-document)). The question form holds a numbered heading, plain-English background (naming decisions in words, never by
id), two to four lettered options with concrete examples and pros/cons, a sourced recommendation,
and a `Next:` prompt. Elsewhere, offers to write files and picks among findings use it too; a
missing input is asked in one plain sentence.
[`skills/grilling/SKILL.md`](../../skills/grilling/SKILL.md) holds the exact template. In the Idea phase,
each question goes to the *log* first
([The log](#the-log)).

A question is an *explained question* or a *quick question*. Four tests decide which: `new` (the
question names something that the thread has not shown), `shape` (it has a flow, a structure, or a
before and an after), `weight` (a wrong pick is hard to undo) and `fork` (the choices lead to
different work). Each yes adds a *part of a question*: `topic` (what the question is about), `shows` (one fenced
block, a Mermaid diagram or a snippet), `cost` (what a wrong pick costs) and `leads` (what each
choice leads to). A question with at least one yes is an explained question and is sent as a
section above its block; a question with four no's is a quick question and is sent as a plain
card. A card of several picks is asked only when the owner truly picks several things: one
recommendation that covers every box is one question of one pick. The tests, the background rule
and the forms of a question are in
[`skills/writing-for-owner/QUESTIONS.md`](../../skills/writing-for-owner/QUESTIONS.md).

### How an agent writes to the owner

The skill `idea-to-code:writing-for-owner`
([`SKILL.md`](../../skills/writing-for-owner/SKILL.md)) is the one home of how a message to the
owner is worded. It holds the reader (a junior developer who has seen only the thread of the run),
the rule that a message is read cold, the level of each phase (the Idea phase and verify explain as
to a junior developer, the build stays quiet), when a thing is drawn as one Mermaid diagram, and the
length of a message (near 300 words outside a round, a longer explanation in an attached file). Two
files go with it: [`QUESTIONS.md`](../../skills/writing-for-owner/QUESTIONS.md) holds the four
tests of a question and when each form of question fits, and
[`MESSAGES.md`](../../skills/writing-for-owner/MESSAGES.md) holds one form for each kind of message
that a session words itself.

Five roads lead to it: the inbox skill orders its load before the first message of a run, each of
the four step commands names it beside the inbox skill, the worker skill and the chief-of-staff
skill name it, and the brief of each sub-agent that writes a guide of the result gate orders its
load. No config key sets a level.

In a run, one call writes, sends and records a round: `context-send ask`
([The command `context-send`](#the-command-context-send)). The agent gives it the questions of the round as a JSON
list, one object for each question with the fields of a `question` record. The command checks every
item, writes one `question` record for each, sends every open question that has no `status` of the
state `sent` as one message to the Inbox thread of the run, and writes a `status` `sent` for each
question that went. A second call posts nothing new, because the message carries the same
idempotency key, and a call with no file sends what waits. With Plannotator off, or when the send
fails, the command prints the round as lettered chat text instead. It sends nothing and writes no
`sent` status, and when a send failed it exits 1 and the questions stay, so that a later call sends
the same round once Plannotator takes it. The agent no longer types the question blocks, and it no
longer sends a round with the tool of its harness, except where the shell names no session: there
the command prints the body and the idempotency key and sends nothing, and the session sends that
round by hand with the tool of its harness (see Where a run talks below).

### Where a run talks

With Plannotator on, a report, a question or a gate of a run goes only to the Inbox thread of the
run, also when the owner types in the chat. The chat gets one line for each message that went to
the thread: what went there and the link of the thread, with no copy of the message. Words that
the owner types in the chat are answered in the chat, with no message to the thread for that
answer; the next question of the run goes to the thread, and the chat line says so. A worker
session, one that the chief of staff started, is exempt from these two rules: it answers the owner
in its thread.

A session sends each message through the command of the log, `context-send`: `ask` for a round of
questions, `stage` for the start of a stage, `say` for a message whose words the session writes
itself, from a text file, and `slice` for the message of a finished slice, from the summary file of the slice. Three sends stay with the session: the first message of a thread and every send of the
debt skill, with the Inbox tool of its harness, and the guided review of a gate. The session sends each guided
review itself, from the files of the guide, the patch and the message, with `plannotator inbox call`, because a
patch of some thousand lines cannot be written out as an argument of a tool; where the shell names no session,
it uses the tool of its harness ([`skills/inbox/SKILL.md`](../../skills/inbox/SKILL.md)). `--print` shows a message and sends nothing: the command prints the body of the message
and the session sends nothing from it. When a shell names no session (no `CLAUDE_CODE_SESSION_ID`),
the command also prints the body of the message and sends nothing; only there does the session send
the printed body by hand, with the tool of its harness. For a round (`ask`) the command prints the
idempotency key on standard error, to pass to that send; `say` and `stage` print no key.

> [!NOTE]
> **Example:** The running example is a made-up change in a small web service that stores
> uploaded files. Its first question, in the question form:
>
> ```text
> ### Error text, Q1 of about 3: What does the refusal tell the uploader?
>
> **Background:** Today the service stores a file with an empty name and answers
> 201. The change will refuse it. The uploader must see what was wrong.
>
> **Options:**
>
> **A. Name the field (recommended)**
> - A 400 error whose message names the field: `filename must not be empty`.
> - Pro: the uploader sees at once which field to fix.
> - Con: one more message in the messages file.
>
> **B. A plain refusal**
> - A 400 error with the generic text `bad request`.
> - Pro: no new message.
> - Con: the uploader must guess what was wrong.
>
> **Recommendation: A.** The service's other errors name their field (the error
> form in the upload handler).
>
> Next: answer A or B.
> ```

The service of the running example has one repo, uses no part of
[`optional-parts.md`](optional-parts.md), and uses one small optional part: check scripts.

## The rules of every phase

These rules hold in every phase:

- **Commits.** Before every commit, the agent loads the `commit` skill
  ([`skills/commit/SKILL.md`](../../skills/commit/SKILL.md)), which picks the type, scope and
  message, guards any changes the owner staged himself, and runs the repo's check command before
  every non-tests commit in a separate call before `git commit`. The agent commits a change only on
  a working branch ([Stage 2: Set-up of build](build.md#stage-2-set-up)) and never amends a
  commit: it makes a new commit, because the branch tip may have moved.
- **Text.** Commit, pull request, issue, comment and release note text is permanent. It never
  carries a session ID, a session link, a "Generated with" footer, a model name in an attribution
  or signature line, or a bare `@name`. By default it carries no attribution line and no `@`
  before a word (code included). A repo's `## Text rules` section sets an `Attribution:` line or a
  looser `Mentions:` rule ([The repo's own files](setup.md#the-repos-own-files));
  [`skills/commit/SKILL.md`](../../skills/commit/SKILL.md) holds the full text-ban rules.
- **Hooks.** When a hook blocks a command, the agent asks the owner. It never works around the
  hook.
- **The repo guide.** The *repo guide* is `AGENTS.md`, else `CLAUDE.md`. Before the agent works in
  a repo, it reads the repo guide, the files that it names and the repo's OpenSpec config, and it
  applies the strictest combination of their rules. It checks the branch before it edits.
- **Defaults.** A rule that these documents call a default holds until the owner sets another.
- **The log and the run folder.** Every phase from Idea to Ship keeps its working files
  in the run folder, and each phase writes what it asks, decides, hears and does to the log of the
  run ([The log](#the-log), [The run folder](#the-run-folder)).

### The log

The *log* of a run is `log.jsonl` in its run folder ([The run folder](#the-run-folder)). It holds
what the run asked, decided, heard and did, from the first record to the last. The skill
`idea-to-code:context` ([`skills/context/SKILL.md`](../../skills/context/SKILL.md)) holds the rules
that each phase follows, and [`skills/context/REFERENCE.md`](../../skills/context/REFERENCE.md)
holds every field, command and exit code.

- **A record:** one JSON object on one line. A record never changes: a later record that names it
  in `about` changes what it counts for. Each record has an id, a time, a phase, a type, a `by`
  (the owner, an agent, a rule, a tool or the net) and a source that says where it came from. The
  types are `question`, `answer`, `decision`, `claim`, `critical`, `want`, `like`, `correction`,
  `event`, `lead`, `artifact`, `interaction`, `proposal`, `confirm`, `status` and `stage`. A type file in
  `skills/context/context_core/types/` says what a record of the type may hold.
- **Where it lives:** in the run folder, as `log.jsonl`, for the whole life of the run. The write
  stage does not move it: when it renames the run folder to the name of the change, the log goes
  with it and an `event` of the kind `rename` records both names. No record holds a home path:
  the core writes `<home>/` in its place.
- **Questions and answers:** the agent asks a round with one call, `context-send ask --run <run
  folder> --file <JSON file>`, which writes each question (a card included, as an item of the file)
  to the log, sends the round and records it, or, with Plannotator off, prints the lettered text of
  `context-print cards --chat`. The agent does not write a question with `context-record add
  question` before it asks. An answer is a record that names the question: an answer that the
  owner types in the chat is written with `context-record answer`, by the owner, with the quote
  and the why. An answer that the owner gives in the Inbox is written by the Inbox reader. An
  answer holds `note`, the note that the owner typed in the Inbox, word for word, and `why`, the
  reason: of a chat answer, of an answer that an agent gave for the owner, or of a rule. A note
  meets the need of a why.
- **Cards:** a question of the kind `multi` is a *card*, a question that the owner answers with
  none, one or several picks ([Glossary and decision
  records](idea.md#glossary-and-decision-records)). `context-send ask` writes it, as an item of its JSON file with `"kind": "multi"`, with
  one object of `choice` (a `label` and an optional `detail`) for each box and `recommended_picks` for
  each recommended label or `None of these`; the agent writes no box `None of these`, and a label
  holds no mark of the recommendation. `context-record answer --pick` writes the answer, once for
  each ticked box or `--pick none`, and a card needs no why. `context-print cards` prints the card
  as a `:::question-multi` block for the Inbox, with the line `Recommended:` that names the labels,
  and `--chat` prints it in the chat with a letter for each box and the line `Recommended:` that
  names the letters. `context-print decisions` lists the picked labels and the boxes under
  `**Not picked:**`. A decision that a later answer replaced gets a new card of its own, so the
  earlier card keeps its ticks.
- **Decisions, doubts and a second look:** each choice between options that a later session or a
  reviewer could need is a `decision`, written when it is made, with its reason and, for a choice
  of an agent, its doubt (`context-record add decision`). A decision that replaces another names
  it with `--replaces`. When an answer replaces another with a different answer, each decision
  that the old one opened waits for a second look, until a `status` of the state `kept`, with a
  reason, keeps it or a new decision replaces it. The least sure choices carry a doubt, and
  `context-print decisions` prints them first in `decisions.md`.
- **Claims:** the grill writes each fact that the design rests on as a `claim` before the first
  question, with its source and the commit that it read. `context-record check --claims` finds a
  claim whose source changed since that commit. The write stage, a resumed run, a refine and the
  build run it, and a claim that changed sends the change to a refine ([Refine a written
  change](idea.md#refine-a-written-change)).
- **Critical marks:** a `critical` record names one requirement of the change as a critical
  behaviour, with one criterion and one sentence why (`context-record add critical`; the owner's
  correction at the plan gate drops it with a `status` of the state `dropped`). The marks end the section Product design of
  `decisions.md`, and `context-record check --change` lists a mark that names no requirement of
  the change ([Critical behaviours](idea.md#critical-behaviours)).
- **Wants, likes and corrections:** a want, a like or a correction that the owner says plainly is
  recorded at once (`context-record add want`, `like`, `correction`), by the owner, with the quote.
  The proposer, `context-propose`, is the net for what the agent misses: a record that it writes
  is a `proposal` that waits for the phase-end batch, as the key `global.capture.proposals` says
  (`confirm`, `direct` or `off`; [Setup](setup.md#the-capture-key)).
- **The note of a lead:** in Verify, each lead that a pass put in the debt log gets one `lead`
  record in the log of the run, once, after the explained file of the pass is shown: `context-record add lead` with
  `--text`, `--file` (with its line), `--read-at` (the commit at which that line was read), `--found-by` and `--debt`, the id of its entry in the debt log. The debt log
  holds the lead and its state; the note lets `context-print resume` and `context-search find`
  see it. A lead takes no status, and a finding that a fix round fixes gets no note
  ([Verify](verify.md#leads-in-the-context-log)).
- **The stage:** a `stage` record holds the name of the stage that a run has just started, in the
  phase of its newest `started` event. The phases and their stages (above) fix the names: a name
  that the phase does not hold is refused. A `stage` record may hold a slice, `S<n>`, so that the
  log says which slice a stage of the build works on. The command `context-send stage "<stage
  name>"` writes the record, and the first act of each stage is that call. A `stage` record is no
  event: the step of a phase still starts and ends with its `started` and `ended` events. From the
  log the command knows where the run stands, so it can draw the stages of the phase and build the
  checklist of the thread with no words from the agent ([The stage opener](#the-stage-opener) and
  [The checklist of the thread](#the-checklist-of-the-thread)).
- **Events:** each step command appends an `event` of the kind `started` when it starts and
  `ended` when its last step is done, or `stopped`, with what the run waits for, when it ends
  early. The newest `thread` event holds the name and the id of the Inbox thread of the run, the
  newest `part` event the place of a change that is one part of a run cut into several changes, and `autonomy` and
  `rename` events record a change of the autonomy and of the name.

The commands, each `python3 <plugin root>/skills/context/<command>.py` with `--run <run folder>`:

| Command | What it does |
| --- | --- |
| `context-record` | Writes a record by hand (`add`, `answer`) and checks the log (`check`, with `--settled`, `--claims` and `--change <change folder>`). |
| `context-print` | Prints a view of the log and writes none: `resume`, `autonomy`, `decisions`, `cards`, `batch`, `name` and `block`. |
| `context-send` | Builds, sends and records a message of the run to its Inbox thread: `ask` (a round of questions), `stage` (the start of a stage), `say` (a free message) and `slice` (the summary of a finished slice). |
| `context-inbox` | Reads the Plannotator Inbox of the linked threads into the log: answers, ticks, notes, reactions and comments. |
| `context-artifacts` | Finds the artifacts of a text or a transcript (a pull request, an issue, a commit, a file) and stamps their state. |
| `context-propose` | Asks a model for the records that no one wrote and writes them as proposals, or as records, as the key `global.capture.proposals` says. |
| `context-search` | Finds the earlier records that may say the same thing as a text, and writes nothing. |
| `context-output` | Turns the owner's answers into a draft of a rule, a check or a document. |
| `context-capture` | The entry of the plugin hooks: it runs the others when an event of the session fires. |
| `context-convert` | Turns the old files of a run at work into its log, once ([`SKILL.md`](../../skills/context/SKILL.md)). |

The prints that the flow reads:

- **`resume`:** what a session reads first: the idea, the autonomy, the last event, the open
  questions, the proposals that wait, the leads, the decisions and what the Inbox brought.
- **`cards`:** the round of the open questions of the run: the section of each explained question
  (its heading and its parts) above its block, then the heading `Quick questions` before the quick ones, as Inbox blocks (`:::question`, and
  `:::question-multi` for a card) or, with `--chat`, as lettered text. `context-send ask` builds
  its message from the same blocks, and adds the line `Replaces: <card>` to the block of a question that replaces another, which the print never writes.
- **`batch`:** the proposals that wait, as one Inbox message for the end of a phase.
- **`decisions`:** `decisions.md` of the change, whose source is the log ([Stage 7:
  Write](idea.md#stage-7-write)); no one edits it.
- **`name`:** checks a title as the name of a run (at most 3 words and 24 characters, with a letter
  or a digit) and prints its kebab form; with `--new` it also refuses a name that a local or
  remote branch, an active change folder or a run folder already holds (a change in the archive
  does not count).
- **`block`:** the note box that starts the pull request of a run, from the newest `thread` event
  and the newest `part` event; `--after-pr <number>` names the pull request before a part of a run above 1
  ([Stage 2: Push and checks](ship.md#stage-2-push-and-checks)).

The hooks of the plugin call `context-capture` when the owner sends a prompt, when a turn ends,
before a compaction and when a session ends. They read the Inbox into the log, record the
artifacts that a prompt names, and print one line that names `context-print resume` after a
compaction. A hook finds the run of the session by the `session` of its newest `event`, and
finds no run in a session that no run names. The hook of a compaction that
the switch `global.compaction_hooks` turns off is another file; the capture hooks stay on.

What is committed: only prints. `decisions.md` of the change folder is the one print that reaches
the repo; the log, the cursor of the Inbox reader and the copy of the Inbox threads stay in the
run folder. A run that an earlier version left with a question ledger and a run file is turned
into a log once, by `context-convert` ([`SKILL.md`](../../skills/context/SKILL.md)).

#### The command `context-send`

`context-send` is the command that sends the messages of a run, each as
`python3 <plugin root>/skills/context/context-send.py <word> --run <run folder>`. Its four words:

- **`ask`** takes a round of questions as a JSON list (`--file <file>`, or `--file -` for standard
  input; `--intro-file <text file>` puts a text before the first block). It works as the section
  How the agent asks a question says.
- **`stage <stage name>`** writes the `stage` record and, at a stage that has an opener, sends the
  opener. `--slice S<n>` (the letter S and a whole number from 1) writes the slice into the record.
  `--file <text file>` adds a text to the opener.
- **`say`** sends the text of `--file <text file>`, unchanged, as one message. It writes no record
  but the status `withdrawn` of each card that it named, and sets no idempotency key. `--done <message id>/<key>` and `--supersedes <message id>/<key>`,
  each as often as needed, reach Plannotator as the lists `done` and `supersedes` of the message:
  a session closes the open item of a gate, and withdraws an open question, with such a message (the command withdraws the card of a question that was settled outside the Inbox on its own, as [The checklist of the thread](#the-checklist-of-the-thread) says).
  The explained file of a pass of verify goes the same way, as a file attached to a message of `say`, to the thread of
  the run when Plannotator is on, and so does the hand-over of a build, with `build-report.md` attached.
- **`slice S<n>`** sends the summary of a finished slice of a build. It takes no file: it reads the
  *slice summary* `slices/S<n>.md` in the change folder of the run. Before it sends, it checks the
  name (`S<n>` of a slice of the change), that every box of the slice is ticked, that the file
  exists and that the summary keeps its limits (at most 250 words of prose, one diagram, one snippet
  of at most 15 lines, and one line that starts with `Departures:`); a refusal exits 1, names each
  broken limit with its count on standard error, and sends nothing, also with `--print`. The message
  holds a first line that names the slice, the *slice diagram*, the summary and the progress line
  `S<n> of <total> done · <done>/<all> tasks`. A second run with the same summary posts no second
  message. It writes no record but the `status` `withdrawn` of each card of a dropped or chat-answered question that it names in `supersedes`, as `say` does, and prints `slice <message id>`
  ([The slice summary](build.md#the-slice-summary)).

Every word but `slice` takes `--print`, `--reply-to <message id>`, `--attach <file>` and `--pull <ref>`; the
last two as often as they are given. `slice` takes `--print` alone. `--done` and `--supersedes` belong to `say` alone. `--print` prints the message and sends nothing, and
`--reply-to` answers a message in place of the thread of the run. The thread is the one that the
newest `event` of the kind `thread` names.

The command sends through the script command of Plannotator, `plannotator inbox call --session
<session> send_message -`, with the message as JSON on standard input, so the text of a question never stands on a command
line. The variable `CONTEXT_PLANNOTATOR` names another program in its place, split as a shell
splits it (a test sets it to a stub). For each message sent the command prints one line: the word,
the message id, and the id of each record that it wrote and that the line can name: `ask` prints the id of each question and of each `sent` status, `stage` the id of its `stage` record, `say` the message id alone, and `slice` the message id. A `status` `withdrawn` that a send writes prints no id. It sends nothing, and exits 0, in three
cases: `global.plannotator` is off, the shell names no session, and `--print`. Every call of
Plannotator names the session of the shell: `plannotator inbox call --session <value of
CLAUDE_CODE_SESSION_ID> <action> -`. After a failed send, `say`, `slice` and `stage` print nothing on
standard output; `ask` still prints the round in the chat form. Exit 1 is a send that Plannotator
refused or that could not run, with the words of the failure on standard error; an item that the
checks of a question refuse (nothing is written); a run with no thread while the switch is on
(`ask`, `say`, `slice`, and `stage` at a stage with an opener); a round that Plannotator took with an answer
that names no card for a question (the question is sent and not recorded); a stage on a run with
no `started` event; and a round whose blocks hold a path under the home folder (the words before
the cards from `--intro-file`, a free message and a stage opener hold no such check). Exit 2 is a
wrong call: an unknown word or option, a missing run folder or file, a file of `ask` that is no
JSON list of objects, a name that is no stage of the phase, or a slice that is not `S<n>` (for `stage --slice` and for the name of `slice`). `slice` also exits 1 on each refusal of its checks: a name that is no slice of the change, a slice with an open task box or with none, a missing summary file, and a summary that breaks a limit. Each word, option and exit code is in
[`REFERENCE.md`](../../skills/context/REFERENCE.md#511-context-send).

#### The stage opener

At some stages `context-send stage` also sends a *stage opener* to the thread: a diagram of the
stages of the phase in order, with the stages before the named one marked as done and the named
one marked as current, then the text of `--file` when one is given. It tells the owner where the run
stands among the stages of its phase. An opener stops nothing: the session goes on with the next
act and waits for no answer to it. At Architecture design, Program design and Slices and tests the
opener holds, after the diagram, what the level before settled: under the heading `Settled at <level
before>`, one line for each decision and each answered question of the scope of that level
(`product`, `architecture`, `program-design`) since the newest `stage` record `Intake` of the Idea phase (the build and verify have a stage `Intake` too, which does not count), in the form
`- <first line of the question>: <the pick or the answer> (you)` for an answer of the owner and
`(the agent)` for a decision or an answer of the agent. A line holds at most 160 characters of the
pick or the answer, the picks of a card are joined with `; `, and a record that a later record
replaced has no line. A level that settled nothing new has the sentence that nothing new was settled
in place of the list. A list past twelve lines goes into the file `openers/<stage name in kebab form>.md` (such as
`openers/architecture-design.md`) under the run folder, which the message attaches, and the body holds the count. One fixed sentence on what the
level settles follows, then the text of `--file`. With no message sent (Plannotator off, `--print`, no session in the shell, a run with no thread, or a send that Plannotator refuses) the list is whole, whatever its length, and the command leaves no file under `openers/` and prints no path. With Plannotator off it prints the line of the stage names, then (at Architecture design, Program design and Slices and tests) the list or the sentence, the fixed sentence and the text of `--file`. With `--print` it prints the body of the message: the diagram first, then the same parts, and no line of the stage names. The
stages that have an opener are Product design, Architecture
design, Program design and Slices and tests of the Idea phase, Intake of the build, Mechanical
checks of verify (so that each pass of verify opens), and Final review of Ship. The opener of a
build draws the slice diagram in place of the six stages ([The slice summary](build.md#the-slice-summary)).
Every other stage
sends no message: it writes its record and updates the checklist of the thread, as the next section
says.

#### The checklist of the thread

With Plannotator on, a message that `context-send` sends carries the checklist of the thread,
which the command builds at the send from the log and from the change folder
(`openspec/changes/<name of the run>/`). The session writes none of it. The checklist starts with
one step for each phase: Idea, Build, Verify and Ship, each `doing` from the newest `started`
event of the phase and `done` from the `ended` event after it. From the first `stage` record of the
build, one step `Build: S<n>` for each slice of `design.md` takes the place of the step Build. A
step of a slice is `done` when every box of its section of `tasks.md` is ticked, `doing` when the
newest `stage` record names the slice, and `todo` otherwise. A step holds no commit hash. Plannotator
accepts at most twelve steps. A list that would pass twelve is folded, each fold only while the list
still passes twelve: first the parts that ended into one step `Parts <first> to <last>`, then the parts to come into one step of that form (one part alone never folds); then Verify and Ship into one step `Verify and ship`; then the slices that
are done in a row, wherever the run stands, into one step `Build: S<first> to S<last>` (each run of
two or more), with a progress line (`S<n> of <total> done · <done>/<all> tasks`) in the note of the
last such step; then the open slices furthest ahead into one last step of that form. These are the
only folds. The slice in work and the open slice right after it each keep a step of their own, so
the checklist never falls back to one step Build. A list that still passes twelve after the five
folds is sent as it is: Plannotator refuses it, and the message goes out with no checklist. With no
change folder, the list holds the four phases alone. A run cut into several changes (its log holds
a `part` event) has one step `Part <n>: <name of the change>`, `done`, before the steps above for each
part of the run that ended, and one step `Part <n>`, `todo`, after them for each part to come. Only the events
and `stage` records after the newest end of a part count for the part in work. A list past twelve
steps folds the parts that ended into one step `Parts <first> to <last>` and the parts to come into
one such step, before the folds above. When Plannotator refuses a message that
carries the list with a `validation_error` (of any kind: no session named, a step or a note past
80 characters) or with an `invalid_arguments` whose message holds `steps:` (a list past twelve
steps), the command sends the message again with no list.
When Plannotator takes that send, the command writes one line on standard error that the checklist
was refused and counts the message as sent; when Plannotator refuses that send too, the send has
failed, unless the message carries `supersedes` and the second refusal is `invalid_supersedes`: then a third
call goes with no `supersedes`. A refusal with another code is not sent again. A message that the
command prints carries no checklist. When Plannotator refuses a message that carries `supersedes` with
`invalid_supersedes` (the person ticked a card that the message withdraws and did not send it), the command
sends it again with no `supersedes`, after the fallback of the list; one line on standard error names the
refs not withdrawn, and the message counts as sent; when that send is refused too, the error of the last
call is on standard error and the exit code is 1. The ticked card stays as the person left it. When
Plannotator took the send with no `supersedes`, the command writes a `status` `withdrawn` with
`refused: <card>` for each card that it named itself, so that no later message names the card again; when the list held only ids of the caller, no `status` is
written.

A message that the command sends also withdraws the card of each question that the run settled
outside the Inbox: a question that was dropped, or answered in the chat. Only a card that was sent
while the newest thread of the run was linked counts; a card of an older thread is left alone. The message names the
card in the list `supersedes`, and the command then writes the state `withdrawn` on the question,
so that no later message names the card again. `context-record add status --state withdrawn` on a question that is still open exits 1 with `question <id> is still open: a withdrawal settles no question`, because a withdrawal settles no question. A question of `ask` that replaces a question
with a card goes out with the line `Replaces: <message id>/<key>` as the last line of its block, and
Plannotator marks the old card as replaced.

At a stage that has no opener the command sends no message, but it still keeps the checklist
current: `context-send stage` replaces the checklist of the thread with the action `steps` of
Plannotator, with no message. It does so only with Plannotator on, a session in the shell, a
thread of the run and no `--print`. A refused or failed update writes one line on standard error,
and the call still exits 0. So the step of a slice shows `doing` from its first stage, also in a
build that sends no message at a tests commit.

### The run folder

A *run* is one piece of work on its way from the idea to Ship. Each run has a *run folder*,
`<home>/.i2c/runs/<project>/<name>/`. It holds the log of the run and its working files that no
commit carries. No other run writes into it, so several runs can go on in one repo side by side,
and a run can stop after a phase and go on in a new session.

- **Where:** in the home folder of the person, outside the repo. `<project>` is the full path of
  the main checkout with each `/` turned into `-`, so every linked worktree finds one folder and
  two checkouts with one folder name get two. `<name>` is the kebab form of the run name (a short
  title of at most 3 words and 24 characters; `PR Rewrite` becomes `pr-rewrite`). The change takes
  the same name, so the folder is not renamed; only a part of a run that was cut into several
  changes takes a name of its own, and the write stage then renames the folder to that change
  name. A folder that an earlier version kept at
  `.i2c/runs/<name>/` under the main checkout is brought over by the next step command of the run.
- **Its state:** the last `event` of the log that is a step is the state of the run. Each step
  command appends `started` when it starts, `ended` when its last step is done, and `stopped`,
  with what the run waits for, when it ends early, for example at a gate that waits for the owner.
  No record is changed or deleted.
- **A run in work:** when the last event is `started`, another session may be at work on the run,
  or a session ended with no event. Before it writes anything, the step command asks the owner
  one question: go on, or stop.
- **Its thread and its part:** when Plannotator is on, the log holds an `event` of the kind
  `thread` (the name and the id of the Inbox thread of the run), and for a change that is one
  part of a run an `event` of the kind `part` (its number, the total and the change before
  it). A later session reads them to write the box of the pull request ([Stage 2: Push and
  checks](ship.md#stage-2-push-and-checks)).
- **Its other files:** the cursor of the Inbox reader, the copy of each linked Inbox thread, the
  drafts of `context-output` in `captures/`, the folders `evidence/` and `scratch/` of the
  side steps, and a folder `review/<head>/` for each head that a gate cut into a guided review: its patches,
  guides and messages, and at the result gate also the map and `parts.json`.
- **Who removes it:** no step command, also not after Ship. The owner removes a run folder by
  hand.

The `grilling` skill holds the command that finds the folder and the layout of a side step, in
[`RUN.md`](../../skills/grilling/RUN.md); the form of each file of the folder is in
[`REFERENCE.md`](../../skills/context/REFERENCE.md#7-files-of-the-run-folder).

## The reading map

The reference has eight documents, all in this folder:

| Document | Holds |
| --- | --- |
| `README.md` | This overview: what the flow is, the three levels, the phases and their stages, who does what, how the agent asks, and the rules of every phase |
| [`idea.md`](idea.md) | Phase 1, Idea, in eight stages |
| [`build.md`](build.md) | Phase 2, Build, in six stages |
| [`verify.md`](verify.md) | Phase 3, Verify, in five stages |
| [`ship.md`](ship.md) | Phase 4, Ship, in four stages, then what happens after main |
| [`other-roads.md`](other-roads.md) | The roads that change the path: a small change, a bug, work outside a change, the debt log |
| [`optional-parts.md`](optional-parts.md) | The eight optional parts |
| [`setup.md`](setup.md) | Setting up a project: what a repo needs, the skills, the project's profile |

Each phase document opens with what the phase is for, its command, what goes in and what comes
out. Its stage list follows, before the first stage: a numbered list with one link to each stage
of the document, and a link to [The phases and their stages](#the-phases-and-their-stages). Each
stage opens with a frame, a table with the rows *Runs*, *Goes in*, *Who acts*, *Checks*,
*Comes out* and *Stops for the owner*. The steps of the stage follow as a numbered list.
A step that does not always run starts with `Optional:` or with `If`. Detail sections of a stage
follow its steps. Callouts use GitHub alerts:

- `> [!IMPORTANT]` marks a moment where the work stops for the owner.
- `> [!NOTE]` marks *Example* (the running example), *Open* (an undecided point and its interim
  rule), *Optional* (where an optional part joins the path), *Status*, and general notes.
