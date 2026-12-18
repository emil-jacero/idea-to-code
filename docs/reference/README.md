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

Some skills call a phase a step, for example the field `step:` of `run.yaml`. A *step command*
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
each question goes to the *question ledger* first
([The ledger](#the-ledger)).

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
- **The ledger and the run folder.** Every phase from Idea to Ship keeps its working files
  in the run folder, and the Idea phase writes each question to the ledger
  ([The ledger](#the-ledger), [The run folder](#the-run-folder)).

### The ledger

The *question ledger* (`questions.yaml`) is one YAML file per piece of work holding every question
the Idea phase puts to the owner and every agent choice reflected in the change's files. The
build and fix round append an entry only when an owner's answer or a departure of a writer
replaces an earlier settlement.

- **Location:** the grill starts it in the run folder ([The run folder](#the-run-folder)) as
  `questions.yaml`; the write stage moves it into the change folder, and archive preserves it.
- **Claims:** the grill records each fact the design rests on before the first question (claim,
  mark `true`, `false` or `open`, source, and commit read at). The write stage, a resumed run, a
  refine and the build re-check a claim when its source file changed since that commit, or every
  time if untracked by git. A changed mark opens one grill entry in the Idea phase; in the build
  it sends the change to a refine ([Refine a written change](idea.md#refine-a-written-change)).
- **Evidence:** an entry that a side step settled names that side step's folder.
- **Cards:** an entry of the kind `multi` is a *card*, a question that the owner answers with none,
  one or several picks ([Glossary and decision records](idea.md#glossary-and-decision-records)).
  `ledger.py ask --multi` writes it, with one `--option` and one `--detail` for each box and a
  `--recommended` list of letters or `none`; the tool adds the last box `None of these`, and a
  label holds no mark of the recommendation. `answer --choice a,c` settles it with the picked
  letters, or `--choice none`, and the note of the owner is its why, though a card needs none.
  In the chat, a card shows a letter and a plain label for each box and one `Recommendation:` line
  that names the letters of the recommended boxes; in the Inbox block the line is `Recommended:`
  and names the labels. No label holds a mark of the recommendation. `pull` settles a card that
  went to the Inbox from its ticked labels, and `pull --leads-to <id>=<value>`, once for each
  entry, writes the document that an answer led to onto an entry that it settles. `decisions.md` lists the
  picked labels and the boxes under `**Not picked:**`. `replace` refuses a card: `ask --multi
  --replaces` asks the same card again as a whole. A decision that a later answer replaced gets a
  new ADR card of its own, written with no `--replaces`, so the earlier card keeps its ticks.
- **Before and after asking:** the agent writes the entry first (options, recommendation,
  predicted answer and observable predicted outcome) and asks from it so the two never drift;
  after the answer, it records what was decided, what it learned, and any newly opened questions.
- **Agent choices and append-only history:** agent choices record the options weighed and any
  governing rule file; replacing an earlier decision appends a new entry without deleting the old.
- **Opened by, second look and doubts:** every new entry names the entry whose answer opened it
  (`--opened-by`), and a choice names a `--con` for each option not picked. When an answer replaces
  another with a different answer, each entry that the old one opened gets a second look: `keep` with a reason, or replace.
  The least sure choices get a `doubt`, and `decisions` prints `decisions.md` from the ledger.
- **Critical marks:** the ledger also holds the list `critical`. A *mark* names one requirement of
  the change as a critical behaviour, with one criterion and one sentence why
  (`ledger.py critical add`; the owner's correction at the plan gate is `critical drop`). The marks
  end the section Product design of `decisions.md`, and the lint lists a mark that names no
  requirement of the change ([Critical behaviours](idea.md#critical-behaviours)).
- **The run name and the pull request box:** four more commands of `ledger.py` serve the name of a
  run and the box that starts its pull request. `name --title "<title>"` checks a title as a run
  name (at most 3 words and 24 characters, with a letter or a digit) and prints its kebab form;
  with `--new` it also refuses a name that a local or remote branch, an active change folder or a
  run folder already holds (a change in the archive does not count). `thread --name "<name>"
  [--id "<id>"]` writes the block `thread` into `run.yaml`, and `part --number <n> --of <total>
  [--after <change>]` the block `part`; a second call replaces the block, and a bad value exits 1
  and writes nothing. `block [--after-pr <number>]` prints the note box of the pull request
  ([Stage 2: Push and checks](ship.md#stage-2-push-and-checks)).
- **An answer that became a rule:** an entry whose answer the owner kept as a rule of the repo
  takes `--leads-to rule` ([Keep an answer](idea.md#keep-an-answer)).

The `observed` field stays empty for later review so decisions can be judged against predicted
outcomes. [`skills/grilling/LEDGER.md`](../../skills/grilling/LEDGER.md) holds the exact YAML
schema and field rules, and the [ledger skill](../../skills/ledger/SKILL.md) writes the file.

### The run folder

A *run* is one piece of work on its way from the idea to Ship. Each run has a *run folder*,
`<home>/.i2c/runs/<project>/<name>/`. It holds the working files of the run that no commit
carries, and `run.yaml`, the state of the run. No other run writes into it, so several runs can go
on in one repo side by side, and a run can stop after a phase and go on in a new session.

- **Where:** in the home folder of the person, outside the repo. `<project>` is the full path of
  the main checkout with each `/` turned into `-`, so every linked worktree finds one folder and
  two checkouts with one folder name get two. `<name>` is the kebab form of the run name (a short
  title of at most 3 words and 24 characters; `PR Rewrite` becomes `pr-rewrite`). The change takes
  the same name, so the folder is not renamed; only a part of a run that was cut into several
  changes takes a name of its own, and the write stage then renames the folder to that change
  name. A folder that an earlier version kept at
  `.i2c/runs/<name>/` under the main checkout is brought over by the next step command of the run.
- **Its state:** `run.yaml` is a list of step events (a step there is a phase). Each step command
  appends `started` when it starts, `ended` when its last step is done, and `stopped`, with what
  the run waits for, when it ends early, for example at a gate that waits for the owner. No event
  is changed or deleted. The last event is the state.
- **A run in work:** when the last event is `started`, another session may be at work on the run,
  or a session ended with no event. Before it writes anything, the step command asks the owner
  one question: go on, or stop.
- **Its thread and its part:** when Plannotator is on, `run.yaml` also holds the block `thread`
  (the name and the id of the Inbox thread of the run), and for a change that is one part of a cut
  run the block `part` (its number, the total and the change before it). A later session reads
  them to write the box of the pull request ([Stage 2: Push and checks](ship.md#stage-2-push-and-checks)).
- **Who removes it:** no step command, also not after Ship. The owner removes a run folder by
  hand.

The `grilling` skill holds the command that finds the folder, the layout, the form of
`run.yaml` and the folder of a side step, in [`RUN.md`](../../skills/grilling/RUN.md).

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
