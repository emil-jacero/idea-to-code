# Idea to Code

Idea to Code is a way to take an idea to merged code with a coding agent. The owner decides, and
the agent does the work. The idea becomes an OpenSpec change, built in thin slices, one at a time.
Where a repo has specs, the tests are written from the spec first, and the code may not change
them. The flow follows Matt Pocock's method (grill, spec, vertical slices, tests first, review),
with OpenSpec changes in place of a spec and tickets. It is built on OpenSpec and on skills adapted
from Matt Pocock's AI Hero skills. The credit and the licence duties are in
[Credit and licence duties](#credit-and-licence-duties).

> [!NOTE]
> **Status:** As of 2026-11-24, a toy trial ran the flow from explore to verify, end to end. No
> real change has gone through the flow yet. A project's profile says which parts it has built.

## 1. Start here

**What the flow is.** The flow takes one change from an idea to main in five steps:

1. [Explore](#step-1-explore): an idea goes in; decisions come out.
2. [Propose](#step-2-propose): the decisions go in; a change folder comes out.
3. [Build](#step-3-build): the change folder goes in; every slice comes out closed, with its
   commits, and nothing is pushed.
4. [Verify](#step-4-verify): the built change goes in; a verified change comes out.
5. [Pull request and archive](#step-5-pull-request-and-archive): the verified change goes in; it
   comes out squash-merged to main.

Explore and propose may run a side step, which settles an open assumption. The side step is not
a sixth step. The build loops while slices are left. Verify loops once, for the fix round.

A *change* is one piece of work in one repo, kept as an OpenSpec change: a folder of files that
says what must be true. A *slice* is a thin, working piece of a change, built and closed on its
own. *Main* is the repo's main branch. A *road* is a way from an idea to main. The *path* is the
main road: five steps for one change in one repo with specs. The path is
[chapter 2](#2-the-path-five-steps-from-an-idea-to-main), the other roads are
[chapter 3](#3-other-roads), and the optional parts are [chapter 4](#4-optional-parts).

![The five steps of the path from an idea to main, who acts at each, the side step that
explore may pause for, and the loops of build and verify.](diagrams/the-path.svg)

*Figure:* The path from an idea to main: five steps, the side step that explore may pause for,
and the two loops.

In a repo with OpenSpec, feature work is always delivered as a change: never as a plan alone, and
never as direct code. A bug fix or a chore may be [work outside a change](#work-outside-a-change).

**What the flow assumes.** A project that uses the flow has:

- git;
- a host with pull requests that squash-merges them;
- OpenSpec 2.x in each repo;
- a coding agent that loads skills and starts fresh sub-agents;
- a test command in each repo.

**Who does what.** The owner decides. The agent finds the facts and does the work.

The *owner* is the person who decides: the owner answers every question, and approves what the
flow leaves to the owner. The *agent* is the coding agent that does the work. In the path figure,
a solid `OWNER` chip marks a routine owner step (Explore, Pull request and archive); a dashed
`OWNER` chip marks conditional involvement (gates when criteria hold, step start, or exception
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

The agent works as one session and many sub-agents. The *session* is the agent conversation that
the owner talks to. It runs the checks, makes every commit and asks the owner each question. A
*sub-agent* is a fresh agent with a clean context, which the session starts for one job. It gets
its whole task in one brief.

A sub-agent, or a run with nobody to answer, never asks the owner. For an owner decision, it stops
and hands the question back, drafted in the question form (below). The session asks the owner,
and a fresh sub-agent of the same role goes on with the answer. Every other choice the sub-agent
makes itself, and lists as an assumption with the question it answered. It never invents an owner
answer.

![An owner decision goes from the sub-agent back to the session, which asks the owner, and every
other choice the sub-agent makes itself and lists as an assumption.](diagrams/owner-decision.svg)

*Figure:* A sub-agent stops for an owner decision, and makes every other choice itself.

A sub-agent commits nothing, ticks no task box and starts no other agent.

These rules hold at every step:

- **Commits.** Before every commit, the agent loads the `commit` skill
  ([`skills/commit/SKILL.md`](skills/commit/SKILL.md)), which picks the type, scope and message,
  guards any changes the owner staged himself, and runs the repo's check command before every
  non-tests commit in a separate call before `git commit`. The agent commits a change only on a
  working branch ([Before the first slice](#before-the-first-slice)) and never amends a commit: it
  makes a new commit, because the branch tip may have moved.
- **Text.** Commit, pull request, issue, comment and release note text is permanent. It never
  carries a session ID, a session link, a "Generated with" footer, a model name in an attribution
  or signature line, or a bare `@name`. By default it carries no attribution line and no `@`
  before a word (code included). A repo's `## Text rules` section sets an `Attribution:` line or a
  looser `Mentions:` rule ([The repo's own files](#the-repos-own-files));
  [`skills/commit/SKILL.md`](skills/commit/SKILL.md) holds the full text-ban rules.
- **Hooks.** When a hook blocks a command, the agent asks the owner. It never works around the
  hook.
- **The repo guide.** The *repo guide* is `AGENTS.md`, else `CLAUDE.md`. Before the agent works in
  a repo, it reads the repo guide, the files that it names and the repo's OpenSpec config, and it
  applies the strictest combination of their rules. It checks the branch before it edits.
- **Defaults.** A rule that this document calls a default holds until the owner sets another.

Apart from the moments that stop for the owner, the agent works alone: it writes the change folder
([Step 2](#step-2-propose)), builds ([Step 3](#step-3-build)), verifies ([Step 4](#step-4-verify)),
pushes the working branch and opens the pull request ([The pull request](#the-pull-request)), and
merges when the merge rule lets it ([The merge](#the-merge)).

**How the agent asks a question.** Every question to the owner uses one form, the *question form*:
one question per message, never a batch. It holds a numbered heading, plain-English background
(naming decisions in words, never by id), two to four lettered options with concrete examples and
pros/cons, a sourced recommendation, and a `Next:` prompt. Offers to write files and picks among
review findings use this form too; a missing input is asked in one plain sentence.
[`skills/grilling/SKILL.md`](skills/grilling/SKILL.md) holds the exact template. In explore and
propose, the agent writes each question to the *question ledger* before asking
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

**How to read this document.** Each step of chapter 2 opens with a compact summary table
(*Goes in*, *Who acts*, *Checks*, *Comes out*), followed by the happy path (*What happens*),
then edge-case stops for the owner and notes, and detail subsections. Callouts use GitHub alerts:

- `> [!IMPORTANT]` marks a moment where the work stops for the owner (*Owner* or *Stops for the
  owner when*).
- `> [!NOTE]` marks *Example* (the running example), *Open* (an undecided point and its interim
  rule), *Optional* (where an optional part joins the path), *Status*, and general notes.

The service of the running example has one repo, uses no part of chapter 4, and uses one small
optional part: check scripts.

Placeholders such as "the test command" are filled in per repo
([The repo's own files](#the-repos-own-files)) and planned in a project's *profile*
([The project's profile](#the-projects-profile)). A *step command* starts a step and ships with
the kit ([The kit](#the-kit)).

## 2. The path: five steps from an idea to main

The path takes one change in one repo with specs from an idea to main. Every part of the flow
shows on it. [Chapter 3](#3-other-roads) gives the roads that change it.

### Step 1: Explore

| Field | Summary |
| --- | --- |
| **Goes in** | An idea, in the owner's own words. |
| **Who acts** | Both: the agent looks up facts and asks; the owner decides. |
| **Checks** | No script check. The grill's stop rule ends the questions ([The grill](#the-grill)). |
| **Comes out** | Decisions in the question ledger and the work on a track, plus the run folder ([The run folder](#the-run-folder)) holding captures of new terms or decision records and side-step evidence. |

**What happens:**

1. The explore command starts explore with the grill added
   ([The explore command](#the-explore-command), [`skills/explore/SKILL.md`](skills/explore/SKILL.md)).
2. The agent checks facts first: it runs the fresh-base check
   ([`CHECKS.md`, Fresh base](skills/slice-build/CHECKS.md#fresh-base)), searches every spec for
   affected behaviour and workflow rules (requirements with never, only, must, always or no), and
   verifies every claim in an issue or report before asking the first question.
3. The grill asks the owner one question per message until no open decision remains
   ([The grill](#the-grill)), recording every question and agent choice in the question ledger
   ([The ledger](#the-ledger)).
4. When an assumption is open, a side step settles it outside explore (the side-step callout in
   [The grill](#the-grill)).
5. Where an optional part adds tracks, the agent asks the track question
   ([The track question](#the-track-question)).

> [!IMPORTANT]
> **Stops for the owner when:**
> - the grill asks a question;
> - the grill asks which seam the tests go at: one question per distinct seam
>   ([The grill](#the-grill));
> - the agent asks the track question (only where an optional part adds tracks);
> - the idea is a design question (the second Owner callout in
>   [The track question](#the-track-question)).

#### The explore command

The explore command runs OpenSpec's generated `openspec-explore` skill and layers on the grill,
the question form, the question ledger, and hand-offs to side steps and record files. It does so
from outside the generated skill ([OpenSpec](#openspec) says why).

Explore is read-only: it never writes code or a change folder. The files it writes itself are the
question ledger and the run folder with its `run.yaml`.

> [!NOTE]
> OpenSpec's generated explore skill lets explore write change files when the owner confirms
> (checked on OpenSpec 2.1.1). The flow does not use that permission.

`improve-codebase-architecture` is another way into the path. It is an
[upstream skill](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/improve-codebase-architecture)
that the plugin does not ship; a reader who wants it installs it from upstream. It scans the code
for modules to deepen, writes a candidate report outside the repo, asks the owner which candidate
to explore, and runs `grilling` on it (offering glossary updates or a decision record for lasting
rejections). The flow counts that grill as the explore grill, and the next step is propose.

> [!NOTE]
> **Optional:** With [tracker issues](#a-tracker-issue-for-several-repos), explore first lists the
> open ones. With [many repos](#many-repos-in-one-workspace), the session first names the repo it
> works in.

#### The grill

The *grill* is the run of questions in explore. Facts come first ([chapter 1](#1-start-here)).
Then `grilling` ([`skills/grilling/SKILL.md`](skills/grilling/SKILL.md)) asks one decision per
question, skipping any question that cannot change the outcome:

- **Order and scopes:** among questions whose prerequisites are answered, it asks first the one
  that opens the most other questions, ordered across three *scopes*: product, then architecture,
  then program design.
- **Program design:** asked only when two real options exist and no written rule (repo guide,
  decision record, glossary or spec) settles it; otherwise the agent decides and logs the choice.
  All five kinds of owner decision are still always asked.
- **Seams:** after decisions fix what is built, it asks the *seams* (the public interface where a
  slice's tests go), one question per distinct seam, stating what each option catches and misses
  ([`skills/grilling/SEAM.md`](skills/grilling/SEAM.md)). Every seam is agreed with the owner
  before the change is written.
- **Answers and contradictions:** every decision is recorded as the owner's answer, delegated
  ("You decide"), or the agent's assumption; an open assumption is never recorded as settled.
  Contradictions are raised for the owner to resolve. A stated requirement is recorded directly.

The grill stops when no open decision remains. After two exchanges with nothing settled, it stops
and names the blocker: a missing fact (the agent finds it), options nobody likes (the agent finds
new ones), or an unready decision (the agent offers "decide later").

> [!NOTE]
> **Optional:** The side step. When only running code or a wider search can settle an open
> assumption, explore or propose runs a *side step* apart from the step, never inside it: a
> throwaway prototype ([`skills/prototype/SKILL.md`](skills/prototype/SKILL.md)) or primary-source
> research ([`skills/research/SKILL.md`](skills/research/SKILL.md)). Research runs and runnable
> checks may run in the background, several at once (keeping the ledger entry open while the grill
> continues). Owner-driven logic demos and UI prototypes run in the foreground, one at a time (UI
> prototypes use a worktree in a temporary folder outside the repo). The side step commits nothing
> and writes no ledger entry: the agent records the finding (appending a replacement entry if a
> propose finding overturns a settled one).
>
> Before starting a side step, the agent creates and names its folder so two side steps never
> share one. A kept side step settling an entry or claim lives in the *evidence folder*
> `evidence/<nn>-<name>/` beside the ledger (in the run folder until propose moves the ledger, and
> in the change folder after that). Other side steps sit in `scratch/<name>/` of the run folder
> and move to `evidence/` if cited later. Propose moves each evidence folder into the change under
> its own name, archived with the change. Prototype files never become product code; the design
> cites the folder. Without a kept side step, the change has no evidence folder. Outside a run,
> research writes to `.i2c/research/<name>/` and prototypes use a temporary folder outside any
> repo.

> [!NOTE]
> **Optional:** Glossary and decision records. When the grill settles a new term or an
> architectural decision, `domain-modeling`
> ([`skills/domain-modeling/SKILL.md`](skills/domain-modeling/SKILL.md)) asks the *capture
> question* and, on the owner's yes, writes a *capture* in `captures/` of the run folder (its
> first line names the target repo file). Propose writes each capture into that file and assigns
> ADR numbers there so concurrent runs never collide, making them readable by later sub-agents. A
> capture waits only while propose can still write it (in explore, and in propose until captures
> are written); after that, in build, in verify, and outside a run, the skill writes the repo file
> immediately. Terms go into the repo's *glossary* and ship in the same pull request as their
> backing spec or code (dropped if the backing is dropped).
>
> A *decision record* (an ADR, as https://adr.github.io/ and Nygard define it; format in
> [`skills/domain-modeling/ADR-FORMAT.md`](skills/domain-modeling/ADR-FORMAT.md)) is offered only
> for an owner's answer to an architecture question that changes a named quality attribute, binds
> the system or a core component, meets a significance criterion, and chose among real options.
> One ADR holds one decision; once on main, larger changes supersede it with a new ADR. Verify
> reviews every added or changed ADR. Repos without an ADR folder use the *decision home* named in
> `rules.decision_records` of `i2c.yaml` (or let `domain-modeling` create a reference file and
> record it as `rules.decision_records.decision_home`); agents never create the ADR folder.
> Cross-repo decisions belong in the store or tracker, not an ADR
> ([An enhancement store](#an-enhancement-store),
> [A tracker issue for several repos](#a-tracker-issue-for-several-repos)).
>
> The file that propose writes stays uncommitted until the build's first commit carries it on the
> owner's yes ([Before the first slice](#before-the-first-slice)). When explore ends with no
> change, captures stay in the run folder and the record of explore lists them.

#### The ledger

The *question ledger* (`questions.yaml`) is one YAML file per piece of work holding every question
explore and propose put to the owner and every agent choice reflected in the change's files. The
build and fix round append an entry only when an owner's answer replaces an earlier settlement.

- **Location:** explore starts it in the run folder ([The run folder](#the-run-folder)) as
  `questions.yaml`; propose moves it into the change folder (or starts it on the fast path), and
  archive preserves it.
- **Claims:** explore records each fact the design rests on before the first question (claim, mark
  `true`, `false` or `open`, source, and commit read at). Propose, and explore when resuming a
  run, re-check a claim when its source file changed since that commit, or every time if untracked
  by git; a changed mark stops propose and sends the owner back to explore.
- **Evidence:** an entry that a side step settled names that side step's folder.
- **Before and after asking:** the agent writes the entry first (options, recommendation,
  predicted answer and observable predicted outcome) and asks from it so the two never drift;
  after the answer, it records what was decided, what it learned, and any newly opened questions.
- **Agent choices and append-only history:** agent choices record the options weighed and any
  governing rule file; replacing an earlier decision appends a new entry without deleting the old.

The `observed` field stays empty for later review so decisions can be judged against predicted
outcomes. [`skills/grilling/LEDGER.md`](skills/grilling/LEDGER.md) holds the exact YAML schema and
field rules.

#### The run folder

A *run* is one piece of work on its way from explore to verify. Each run has a *run folder*,
`.i2c/runs/<name>/`. It holds the working files of the run that no commit carries, and
`run.yaml`, the state of the run. No other run writes into it, so several runs can go on in one
repo side by side, and a run can stop after a step and go on in a new session.

- **Where:** under the root of the main checkout of the repo, also when a step command runs in a
  linked worktree. `<name>` is the short name of the idea, and propose renames the folder to the
  change name. `.i2c/` holds a `.gitignore` with the one line `*`, so git ignores the folder, and
  a repo needs no line of its own.
- **Its state:** `run.yaml` is a list of step events. Each step command appends `started` when it
  starts, `ended` when its last step is done, and `stopped`, with what the run waits for, when it
  ends early, for example at a gate that waits for the owner. No event is changed or deleted. The
  last event is the state.
- **A run in work:** when the last event is `started`, another session may be at work on the run,
  or a session ended with no event. Before it writes anything, the step command asks the owner
  one question: go on, or stop.
- **Who removes it:** no step command, also not after verify. The owner removes a run folder by
  hand.

The `grilling` skill holds the command that finds the folder, the layout, the form of
`run.yaml` and the folder of a side step, in [`RUN.md`](skills/grilling/RUN.md).

#### The track question

The *track question* ends explore and puts the work on a *track*. Without an optional part that
adds tracks, there is only one track (one change in one repo), so the agent skips the question and
proceeds to step 2.

> [!NOTE]
> **Optional:** An [enhancement store](#an-enhancement-store) adds questions 1 and 2 here, and
> [tracker issues](#a-tracker-issue-for-several-repos) add question 3. A project asks only the
> questions of the parts it has, in this order:
>
> 1. Does the work deliver a line of a live entry? Yes: it goes through that entry
>    ([An enhancement store](#an-enhancement-store)).
> 2. Is it a major feature? Yes: it becomes an enhancement in the store (same part).
> 3. Does it touch several repos? Yes: one tracker issue ties one change per repo
>    ([A tracker issue for several repos](#a-tracker-issue-for-several-repos)).
>
> All no: one change in one repo.

> [!IMPORTANT]
> **Owner:** Where an optional part adds tracks, the owner answers the track question in the
> question form, with the agent's recommended track.

> [!IMPORTANT]
> **Owner:** A design question is an idea of the form "how do we make X possible". For one, the
> agent presents the researched design with its recommendation, the open questions and one
> proposed next step, and stops. No change folder, enhancement entry
> ([An enhancement store](#an-enhancement-store)), branch or pull request comes before the owner
> approves the design.

> [!NOTE]
> **Example:** The owner's idea: "An upload with an empty file name should be refused, so the
> uploader sees the mistake at once." The agent looks up two facts: the handler stores such a file
> and answers 201, and existing errors name their field. It asks three questions, one per message:
> (1) refusal text (owner picks A: 400 with `filename must not be empty`), (2) whether whitespace
> counts as empty (owner picks A: yes), and (3) test seam (owner picks A: `POST /files`, catching
> both the 400 and the absence of a stored file). With no optional tracks, the work is one change
> in `upload-service`, and explore writes the three entries into the question ledger.

### Step 2: Propose

| Field | Summary |
| --- | --- |
| **Goes in** | Decisions from step 1 in the question ledger ([The ledger](#the-ledger)); propose reads them from the file, so it runs in the explore session or a new one (or starts here on [the fast path](#the-fast-path)). |
| **Who acts** | The agent writes the change folder; the owner acts conditionally (at the default-on [plan gate](#owner-gates) when its criteria hold, or on an open decision, open seam, or stop below). |
| **Checks** | OpenSpec's validate before the plan gate; the *slice check* script where configured (check-scripts callout in [Per slice](#per-slice)); four read-only checks on [the fast path](#the-fast-path). |
| **Comes out** | A change folder stating what must be true, slice by slice. |

**What happens:**

1. The propose command ([`skills/propose/SKILL.md`](skills/propose/SKILL.md)) runs OpenSpec's
   `openspec-propose` skill. It plans only and writes no code.
2. It runs the fresh-base check, searches every spec for affected behaviour or workflow rules
   (even in unnamed specs) so every broken requirement gets a delta, and reads decisions from the
   question ledger.
3. It writes the [change folder](#the-change-folder) following the repo's artifact rules
   ([OpenSpec](#openspec)), moves the ledger and kept evidence folders into the change folder
   (recording any new choices there), writes each capture of the run into its repo file (the
   records callout in [The grill](#the-grill)), and runs OpenSpec's validate and any configured
   slice check script.

> [!IMPORTANT]
> **Stops for the owner when:**
> - on the fast path, one of its first three checks fails ([The fast path](#the-fast-path));
> - a change of the same name already exists;
> - an owner decision is open (propose asks it as one question; on the fast path this fails the
>   second check instead);
> - a seam is still open (propose asks one question per distinct seam before writing, including on
>   the fast path).

> [!NOTE]
> **Optional:** With [owner gates](#owner-gates), propose ends with the plan gate, which may stop
> for the owner.

> [!NOTE]
> The slice check has no by-hand form, and OpenSpec's validate never reads `design.md` (OpenSpec
> 1.17.0 and 2.1.0). Without check scripts, no Slices form check runs in this step.

#### The change folder

The *change folder* sits at `openspec/changes/<name>/` and holds:

- `proposal.md`: why the change exists and what it changes.
- Delta specs (`specs/<capability>/spec.md`): ADDED, MODIFIED or REMOVED requirements using SHALL
  or MUST with WHEN/THEN scenarios; archive folds them into the repo's *main specs* (delivered
  behaviour only).
- `design.md`: the design, including `## Slices` ([The Slices section](#the-slices-section)).
- `tasks.md`: one task section per slice ([The task sections](#the-task-sections)).
- `evidence/<nn>-<name>/`: present only when a side step ran (side-step callout in
  [The grill](#the-grill)).
- `questions.yaml`: the question ledger ([The ledger](#the-ledger)).

OpenSpec's `openspec-new-change`, `openspec-continue-change` and `openspec-update-change` skills
build or revise planning files part by part.

> [!NOTE]
> **Optional:** User stories. `proposal.md` holds a `## User stories` list (at most about seven
> lines by default, `As a <actor>, I want <feature>, so that <benefit>`). Changes with no
> user-visible behaviour write none. Verify then runs the *user-story check* to ensure a
> requirement covers each story.

> [!NOTE]
> **Optional:** With an [enhancement store](#an-enhancement-store), a change that delivers a line
> of a live entry names the entry and the line in its proposal.

> [!NOTE]
> **Open:** One split is tentative: OpenSpec's generated skills keep writing the change files, and
> the [kit](#the-kit) skills give them input and check them. Until it is settled, a project works
> with that split.

#### The Slices section

The `## Slices` section of `design.md` holds one *slice block* per slice, headed
`### S<n>: <name>`, with four fields:

- `Delivers`: what the slice delivers, such as the scenarios it makes true.
- `Seam`: the public interface where the slice's tests go, agreed in explore or propose.
- `Depends on`: the slices it needs first, or "none".
- `Done when`: when the slice is done. This *Done when line* needs a test too unless it only
  restates that the delivered scenarios pass.

Every slice is a real slice. None is a try-out: that is the side step's job.

#### The task sections

A *task section* is one `## N.` section of `tasks.md`. Section N holds every task of slice SN and
nothing else. The slice's code commit ticks its boxes ([Per slice](#per-slice)).

> [!NOTE]
> Put any extra line of a task section directly under its `## N.` heading: a line there is safe
> (OpenSpec 1.17.0 and 2.1.0). A plain paragraph line right after a checkbox line is glued onto
> that task (OpenSpec 2.1.0). OpenSpec's validate warns, and with `--strict` fails, when a task id
> does not match its section number or when ids repeat (built-in schema `spec-driven`, OpenSpec
> 1.17.0 and 2.1.0).

> [!NOTE]
> **Example:** Propose writes `openspec/changes/refuse-empty-file-name/` (no evidence folder) with
> two slices and matching task sections; the slice check script passes. The delta spec, slice
> blocks and task sections:
>
> ```text
> // specs/upload/spec.md
> ### Requirement: Refuse an empty file name
> The service SHALL refuse an upload whose file name is empty or holds only spaces.
>
> #### Scenario: Empty file name
> - WHEN a client uploads a file with the file name ""
> - THEN the service answers 400 with an error that names `filename`
> - AND it stores no file
>
> // design.md, section ## Slices
> ### S1: Refuse an empty file name
> Delivers: scenario Empty file name
> Seam: the upload API, POST /files
> Depends on: none
> Done when: scenario Empty file name passes
>
> ### S2: Refuse a file name of only spaces
> Delivers: scenario Blank file name
> Seam: the upload API, POST /files
> Depends on: S1
> Done when: scenario Blank file name passes
>
> // tasks.md
> ## 1. Refuse an empty file name
> - [ ] 1.1 Check the file name in the upload handler
> - [ ] 1.2 Answer 400 with an error that names `filename`
>
> ## 2. Refuse a file name of only spaces
> - [ ] 2.1 Treat a file name of only spaces as empty
> ```

### Step 3: Build

| Field | Summary |
| --- | --- |
| **Goes in** | The change folder with its Slices and task sections (or task sections alone on [No Slices section](#no-slices-section)). |
| **Who acts** | The agent runs the build; the owner acts conditionally (starts the build, and answers only on a stop below or a handed-back decision). The session writes no test or code; for each slice it starts a fresh test writer, then a fresh code writer (code writer only in a [repo without specs](#a-repo-without-specs)). |
| **Checks** | Per slice: the gate, the red check, the test-lock check, and the test command before the code commit ([Per slice](#per-slice)). |
| **Comes out** | Every slice closed on the working branch with its tests and code commits, nothing pushed, and the final report in `build-report.md` ([The final report](#the-final-report)). |

**What happens:**

1. The owner starts the build with `/idea-to-code:build` (or a request in words, which loads the
   build command; [Steering the build](#steering-the-build), [`skills/build/SKILL.md`](skills/build/SKILL.md)).
   The build command loads `slice-build` ([`skills/slice-build/SKILL.md`](skills/slice-build/SKILL.md))
   and runs no generated skill of OpenSpec.
2. Once before the first slice, the session sets up the repo root, default branch, fresh base,
   working branch, and apply guidance ([Before the first slice](#before-the-first-slice)).
3. One `slice-build` run builds every slice in order, never in parallel, running parts (a) to (g)
   for each slice ([Per slice](#per-slice)) and finishing with `build-report.md`
   ([The final report](#the-final-report)).

> [!IMPORTANT]
> **Stops for the owner when:**
> - at the start, when no change is named and several changes are active: which change to build;
> - before the first slice ([Before the first slice](#before-the-first-slice)): no default branch
>   matches, an unrelated change sits in the tree, whether the first commit carries a term or
>   decision record that propose wrote, an apply-guidance clash, or an unconfigured required command;
> - during the build: ambiguous resume trailers, a blocked gate, a failed or unwritable tests
>   commit trailer block ([Per slice](#per-slice)), an exhausted retry ([When a part fails](#when-a-part-fails)),
>   a writer handing back an owner decision ([chapter 1](#1-start-here)), an unsettled or repeated
>   disputed test ([A disputed test](#a-disputed-test)), or a bug in older code blocking the slice
>   ([A bug found during the build](#a-bug-found-during-the-build));
> - after the last slice: the check command fails at the commit of `build-report.md`
>   ([The final report](#the-final-report)).

#### Before the first slice

The session sets up once ([`skills/slice-build/SKILL.md#before-the-first-slice`](skills/slice-build/SKILL.md#before-the-first-slice)):

1. Run every git and file command from the repo root, and check `git status`.
2. Resolve the *default branch* (remote default, else `main`, else `master`; recorded as
   `Base: <branch>` in `build-report.md`) and run the fresh-base check (a clean default branch
   fast-forwards; a behind default branch with local work stops the run). Exact shell commands
   live in [`CHECKS.md`, Default branch](skills/slice-build/CHECKS.md#default-branch) and
   [`CHECKS.md`, Fresh base](skills/slice-build/CHECKS.md#fresh-base).
3. Select or create the *working branch* (the current branch if not the default branch, else a
   branch named after the change or as the repo's apply guidance specifies) before any commit.
4. Read `operations.apply` guidance in `openspec/config.yaml`.

> [!NOTE]
> **Optional:** With [many repos](#many-repos-in-one-workspace), the session first resolves which
> repo the work is about. With [owner gates](#owner-gates), the session reads `gates.json` and
> does not start while an enabled plan gate has no outcome.

> [!IMPORTANT]
> **Owner:** The session asks one question each for: a missing default branch, any unrelated
> working-tree change, whether the first commit carries a term or decision record that propose
> wrote (the change folder is carried without asking), any clash with apply guidance (such as "one
> commit per section"), and any required command missing from OpenSpec config (such as the test
> command). Setup finishes once the session is at the repo root on the working branch with a clean
> tree and every question answered.

#### Per slice

Each part starts only when the part before it is done. A *writer* is a fresh sub-agent of the
build or fix round: the test writer writes only tests, and the code writer writes only code. Full
part-by-part rules and writer briefs live in
[`skills/slice-build/SKILL.md#per-slice`](skills/slice-build/SKILL.md#per-slice) and
[`skills/slice-build/BRIEFS.md`](skills/slice-build/BRIEFS.md).

![The seven parts of a slice, (a) to (g), each marked as the session, a sub-agent or a check,
and the two commits that close it: tests, then code.](diagrams/per-slice.svg)

*Figure:* The seven parts of a slice, which closes with two commits: tests first, then code.

- **(a) Gate.** Checks that every task box of every slice in `Depends on` is ticked; otherwise the
  build stops (for example, "S2 is blocked by S1").
- **(b) Test writer.** A fresh sub-agent loads `tdd` ([`skills/tdd/SKILL.md`](skills/tdd/SKILL.md))
  and writes tests at the slice's Seam for every delivered scenario and Done when line, taking
  expected values from the spec only. It may add compile-only *stubs* (signatures and minimal
  wiring that raise the language's "not implemented" error and never return a value; exact stub
  rules in [`skills/slice-build/BRIEFS.md`](skills/slice-build/BRIEFS.md)). When deepening a
  module, it removes replaced tests (`codebase-design`).
- **(c) Red check.** Every new test must fail before production code exists, on a behaviour
  assertion or a stub's "not implemented" error (never a syntax, build, import, or fixture error).
  A passing test or an uncovered scenario fails the *red check*. Exception: a *guard test* covers
  preserved pre-existing behaviour (passing by design, marked by the test writer and listed in the
  build report without asking the owner). A *tests-only slice* (`Delivers:` starts with
  `Tests only:`) runs a *break check* instead, briefly breaking the covered code to prove each
  guard test fails.
- **(d) Tests commit.** The session commits only the test files, stubs, and uncommitted
  change-folder files (`gates.json` included, plus any term or decision record that propose wrote
  on the owner's yes, and for a fix slice its new slice block and task section). The build never
  makes a commit holding only `gates.json`. The commit uses the repo's tests commit title form
  (default `test(<scope>): <what the tests cover>`) and ends with `Tests-For: <slice name>` (for
  example, `Tests-For: S1`), written and verified via git trailers. If the trailer block is wrong
  or git cannot write it, the build stops for the owner rather than amending (exact trailer command
  and verification mechanics in [`skills/slice-build/SKILL.md`](skills/slice-build/SKILL.md) and
  [`skills/commit/SKILL.md`](skills/commit/SKILL.md)). The session keeps the commit hash in its
  own notes.
- **(e) Code writer.** A second fresh sub-agent replaces each stub and writes production code
  until the tests pass, doing every task of the section and nothing beyond. It may not edit, add,
  delete or rename any test file or fixture, and never special-cases a test input. For unexplained
  failures it may load `diagnosing-bugs` ([`skills/diagnosing-bugs/SKILL.md`](skills/diagnosing-bugs/SKILL.md)).
- **(f) Test-lock check.** Any test file changed, added, deleted or renamed since the slice's
  newest tests commit, committed or not, fails the *test-lock check* (details in
  [`skills/slice-build/CHECKS.md#test-lock`](skills/slice-build/CHECKS.md#test-lock)). No hook
  blocks edits: this check is the guard.
- **(g) Code commit.** Once the test command passes, the session ticks every box of the slice's
  task section and commits the code and `tasks.md` via `commit` (which runs the check command).
  This *code commit* closes the slice, and the next slice starts at (a).

Each test correction adds one more tests commit before the code commit. A build can resume: slices
whose boxes are all ticked are skipped, and a branch ending in tests commits resumes at the code
writer of the slice named by their `Tests-For` trailer (never by commit title). Ambiguous or
mismatched trailers stop for the owner ([`skills/slice-build/CHECKS.md#resume`](skills/slice-build/CHECKS.md#resume)).

> [!NOTE]
> OpenSpec's apply output is a flat task list, with no sections and no dependencies (OpenSpec
> 1.17.0 and 2.1.0), so the gate reads `design.md` and `tasks.md` directly.

> [!NOTE]
> **Optional:** Check scripts in place of checks by hand. With `parts.check_scripts` on in
> `i2c.yaml`, a repo may provide a slice check script (`commands.slice_check`, run after propose,
> at verify, and as each slice's gate) and a test check script (`commands.test_check`, run as
> each slice's red check and test-lock check). Verify and its fix round do not run the test check
> (verify uses its own
> whole-branch test-lock check, and the fix round checks by hand). Without scripts, the session
> runs all checks by hand ([`skills/slice-build/CHECKS.md`](skills/slice-build/CHECKS.md)). No
> check script ships with the kit.

> [!NOTE]
> The *test command* is `commands.test` and the [check command](#the-repos-own-files) is
> `commands.check` in `i2c.yaml`. Because `commit` runs the check command before every non-tests
> commit, the build does not repeat it. If `commands.test` is absent (or `commands.check` in a
> repo without specs), the session asks the owner once before the
> first slice with the command it found in build files as recommendation, never guessing.

> [!NOTE]
> **Example:** The owner asks in words to build, loading `/idea-to-code:build`. The session sets
> `Base: main`, switches to `refuse-empty-file-name`, and runs S1: gate passes, test writer adds
> `test_empty_file_name_is_refused` at `POST /files`, red check sees `expected 400, got 201`,
> tests commit 1 carries `tests/test_upload.py` and the change folder with `Tests-For: S1`, code
> writer updates `upload/handler.py`, test-lock check and `pytest` pass, and code commit 2 ticks
> 1.1 and 1.2. S2 runs the same way (commits 3 and 4). The session then writes and commits
> `build-report.md` alone as commit 5:
>
> ```text
> test(upload): cover the empty file name refusal
> feat(upload): refuse an empty file name
> test(upload): cover a file name of only spaces
> feat(upload): refuse a file name of only spaces
> ```

#### When a part fails

These defaults ([chapter 1](#1-start-here)) hold when a part fails (full retry and recovery rules
in [`skills/slice-build/FAILURES.md`](skills/slice-build/FAILURES.md)):

- **Baseline run:** before the first slice, the session runs the test and check commands once so
  pre-existing failures surface before any writer starts.
- **Failed red check:** up to three fresh test writers follow the first, each given the failing
  test output.
- **Failed test-lock check:** the session restores test files from the newest tests commit,
  removes any added test files, and starts one fresh code writer with the finding.
- **Failed code-writer tests or check command:** one fresh code writer gets the output (after a
  failed check command, the session first unticks the slice's task boxes).
- **Base failure vs checkout failure:** when a command fails on an untouched test, the session
  checks a clean checkout of the default branch. If it fails identically there, it is a *base
  failure* (owner decides once: leave out, fix here, or run an approved alternate form; recorded
  in `build-report.md` for verify; [`CHECKS.md`, A failure that the default branch has too](skills/slice-build/CHECKS.md#a-failure-that-the-default-branch-has-too)).
  If a clean checkout of the current commit passes, it is a *checkout failure* caused by untracked
  local state, which the owner clears ([`CHECKS.md`, A failure of the checkout](skills/slice-build/CHECKS.md#a-failure-of-the-checkout)).
  Configured commands always run as written unless the owner approves a changed form.

> [!IMPORTANT]
> **Owner:** When the last retry still fails, the build stops and puts the failure to the owner as
> one question with the evidence.

#### A disputed test

A *disputed test* is a committed test that the code writer says is wrong. The spec rules on it,
never the code writer. The steps below are defaults ([chapter 1](#1-start-here); full mechanics in
[`skills/slice-build/FAILURES.md`](skills/slice-build/FAILURES.md)).

![A fresh test writer rules on a disputed test by the spec, the owner answers when the spec
cannot settle it or the test is disputed a second time, and the work then comes
back.](diagrams/disputed-test.svg)

*Figure:* A disputed test, from the dispute to the work coming back: two rulings by the spec,
and one answer by the owner.

The session restores test files and stashes the code writer's other edits. A fresh test writer
that has never seen the code reads the test, spec, and evidence and rules on each dispute: if the
spec backs the code writer, it corrects the test; if the spec backs the test, the test stands.
Any correction passes the red check while code stays stashed and becomes a new tests commit. The
stashed work then returns and a fresh code writer runs part (e) with the rulings.

> [!IMPORTANT]
> **Owner:** When the spec is silent or unclear, or the same test is disputed a second time, the
> session puts the test, spec text, and both writers' evidence to the owner as one question. The
> owner's answer replaces the ruling; if it calls for a correction, a fresh test writer makes it.

> [!NOTE]
> **Optional:** A [repo without specs](#a-repo-without-specs) has no spec to rule by, and its own
> rule for a disputed test.

#### A bug found during the build

The code writer reports every bug it finds ([`skills/slice-build/BRIEFS.md`](skills/slice-build/BRIEFS.md)).
These routes are defaults ([chapter 1](#1-start-here)):

- **Reached by a test, or in new uncommitted code:** the code writer fixes it and lists it under
  `Bugs fixed` with a minimised repro, seam, and confirmed hypothesis; the final report records it.
- **Unreached, in code committed by an earlier slice of this change:** the code writer leaves it
  under `Bugs left`. After the current slice's code commit, the session appends a *fix slice* (a
  new slice block in `design.md` and one-task section in `tasks.md`, with `Done when` stating the
  minimised repro) and builds it next.
- **In code older than the change:** recorded as a *lead* (a finding listed in the report only).

> [!IMPORTANT]
> **Owner:** A bug in code from before the change goes to the owner as a scope question only when
> the slice cannot be done without the fix.

#### The final report

After the last slice, the session gives the owner one report and writes the same text to
`build-report.md` in the change folder, committed alone after the last code commit
([`skills/slice-build/SKILL.md#after-the-last-slice`](skills/slice-build/SKILL.md#after-the-last-slice)).
It records:

- `Base: <branch>`, each slice's commits (hash and title), and the `Project rules:` and
  `Check command:` lines once for the build;
- every assumption (with the question it answered), bug fixed, fix slice, lead, disputed test
  (ruling and correction commit), guard test, base/checkout failure (with owner answer), failed
  check, and stop (including resume point).

A build stopped before its last slice writes no `build-report.md`; the resumed run writes it. If
the check command fails on the report commit, the session asks the owner to correct and recommit
or stop. Failed-check entries show when the test lock fired so the owner can add a hook if wanted.
The build session then names `/idea-to-code:verify <change>` for the owner to run in a fresh
session and does not start verify itself.

### Step 4: Verify

| Field | Summary |
| --- | --- |
| **Goes in** | Every slice closed on the working branch, nothing pushed, and `build-report.md` committed. |
| **Who acts** | The agent runs verify (a fresh verify session, plus fresh writers in the fix round); the owner acts conditionally (starts verify in a fresh session, never in the build session; reviews the default-on [result gate](#owner-gates) when its criteria hold; and answers any fix-round question or stop below). |
| **Checks** | Test command, check command, slice check script (if configured), whole-branch test-lock check, repo verify rules (`code-review` + unasked-work check), and OpenSpec's spec/design/task comparison. |
| **Comes out** | A verified change, or an open finding put to the owner ([The fix round](#the-fix-round)). |

**What happens:**

1. The verify command ([`skills/verify/SKILL.md`](skills/verify/SKILL.md)) starts verify in a fresh
   session, running parts 2 and 3 itself and OpenSpec's `openspec-verify-change` for part 4.
2. It resolves the default branch, runs the test command, check command, any configured slice
   check script, and (in a repo with specs) the whole-branch test-lock check.
3. It applies the repo's [verify rules file](#the-verify-rules-file).
4. It runs OpenSpec's comparison of code against specs, design, and tasks.
5. It writes its report as text to the owner on every pass (including the second pass after a fix
   round), naming `Base: <branch>` and any previously answered offences or past-commit findings,
   before starting a fix round or result gate.
6. With no open finding, verify passes. With findings, one [fix round](#the-fix-round) runs,
   appending its `## Fix round` section to `build-report.md`.

> [!IMPORTANT]
> **Stops for the owner when:**
> - at the start, when no change is named and several changes are active: which change to verify;
> - no default branch matches ([Before the first slice](#before-the-first-slice));
> - the config names no test command (or no check command in a [repo without specs](#a-repo-without-specs));
> - in the fix round, each unanswered test-lock offending commit (keep edit or restore test), each
>   unanswered past-commit finding (keep or stop), and the stops listed in
>   [The fix round](#the-fix-round).

> [!NOTE]
> **Optional:** With [owner gates](#owner-gates), the result gate follows a passed verify, and may
> stop for the owner.

> [!NOTE]
> At verify, the test lock checks the whole working branch (`<default branch>..HEAD`), with or
> without check scripts: no commit without a valid `Tests-For` trailer (slice name or `verify`)
> may touch a test file, and no uncommitted test-file change may sit in the tree
> ([`CHECKS.md`, Test lock at verify](skills/slice-build/CHECKS.md#test-lock-at-verify)). Because
> the flow never amends, an offending commit stays in history and only the owner's answer (keep or
> restore, recorded with its full hash in `build-report.md`) clears it for later passes. An
> uncommitted test change is never answered away. A recorded base failure stays non-blocking only
> if it still fails on the default branch.

#### The verify rules file

The *verify rules file* (`openspec/verify.md`, never written by OpenSpec) holds the repo's own
verify rules and two verify checks:

- **The code review.** `idea-to-code:code-review` ([`skills/code-review/SKILL.md`](skills/code-review/SKILL.md))
  reviews the change once per verify run against the repo's *written standards* (guide, standards
  files, and `rules.written_standards` of `i2c.yaml`) and a fixed smell baseline only (OpenSpec
  checks the specs).
  It remains callable by hand on any branch.
- **The check for unasked work.** Every added behaviour must be asked for by a requirement,
  scenario, task, or Done when line; any unasked behaviour is a finding.

> [!NOTE]
> **Optional:** With user stories, the user-story check is a verify check too (the user-stories
> callout in [The change folder](#the-change-folder)).

The verify command applies the verify rules file where it exists
([Steering verify](#steering-verify)); without one, it loads `code-review` once and checks for
unasked work by hand.

> [!NOTE]
> **Open:** A repo whose verify rules file does not call the code review gets no code review at
> verify. The load by hand holds only in a repo with no verify rules file. Until this is decided,
> the profile records which repos have a verify rules file without the code review.

#### The fix round

The *fix round* is the single round after verify that resolves findings. The verify session loads
`slice-build` ([`skills/slice-build/FIX-ROUND.md`](skills/slice-build/FIX-ROUND.md)): fresh
writers do the work, the session commits, the retry defaults of
[When a part fails](#when-a-part-fails) apply, and no bug becomes a fix slice.

The session sorts each *finding* into one of five routes:

- **Fix:** cites something written (unticked task, unmet requirement/scenario, unasked behaviour,
  or breached written standard; also a failed test or check command). Inside a change, refactoring
  happens only as a Fix finding citing a written standard.
- **Test first:** a Fix finding needing a test added or changed before production code.
- **Owner:** needs a spec change, is unasked behaviour worth keeping, is an unanswered base
  failure, or is a verify test-lock offence (restoring a test adds a `Tests-For: verify` tests
  commit; keeping records the answer in `build-report.md`).
- **Lead:** a smell with no cited rule, listed in the report only.
- **Past commit:** a commit-message rule breach in history (never amended; owner chooses keep,
  recorded in `build-report.md`, or stop, leaving it open).

Owner answers for `lock`, `past`, and `base` findings are recorded under `### Answers` in
`## Fix round` of `build-report.md`
([`CHECKS.md`, Answers in the build report](skills/slice-build/CHECKS.md#answers-in-the-build-report)).

> [!NOTE]
> A lead that the report lists does not keep verify from passing. This is a default
> ([chapter 1](#1-start-here)): a rule of the repo guide may say that a listed lead is an open
> finding.

![The fix round sorts each finding into one route, puts each Owner finding and each Past commit
finding to the owner, and runs the Fix and Test first findings in five parts.](diagrams/fix-round.svg)

*Figure:* The fix round sorts each finding into one route, and runs the Fix and Test first
findings in its five parts.

The round runs five parts in order:

1. One fresh test writer adds tests for Test first findings; red check runs; session makes a
   `Tests-For: verify` tests commit (carrying any owner-approved spec edits on the round's first
   commit).
2. One fresh code writer fixes every Fix and Test first finding across every matching place in the
   diff, with test files locked at the starting commit.
3. The test-lock check runs against that commit.
4. The test command passes; the session ticks completed task boxes and commits the fix.
5. The session appends the round's report (findings, commits, questions, leads, `Project rules:`,
   `Check command:`, and any `lock`/`past`/`base` answers) to `build-report.md`, commits it alone,
   and runs verify once more.

An owner answer requesting a fix moves the finding to Fix; keeping unasked behaviour updates the
delta spec and closes it; changing the spec updates the delta spec and routes to Test first. Only
one fix round runs per verify (apart from a round triggered by the owner at the result gate;
[Owner gates](#owner-gates)).

> [!IMPORTANT]
> **Owner:** The session puts each of these to the owner as one question:
> - a tests commit of an earlier fix round at the end of the working branch, before sorting;
> - each Owner finding other than a test-lock offence or past-commit finding (covered in
>   [Step 4](#step-4-verify)), before the code writer starts;
> - every bug on a `Bugs left` line;
> - any finding still open after the second verify ([The pull request](#the-pull-request) says
>   what this blocks);
> - any stop from [When a part fails](#when-a-part-fails), a failed check command on
>   `build-report.md`, or a handed-back owner decision.

> [!NOTE]
> **Optional:** A [repo without specs](#a-repo-without-specs) changes verify and the fix round.

> [!NOTE]
> **Example:** Tests, check command, slice check, test lock, and OpenSpec comparison pass. Code
> review finds one written-standard breach (error text inline instead of in `upload/messages.py`)
> and one smell with no cited rule (Primitive Obsession). In the fix round, the breach is Fix and
> the smell is a lead. A fresh code writer moves the message to `upload/messages.py` with tests
> locked; test lock and `pytest` pass; commit 6 lands the refactor and commit 7 appends the fix
> round to `build-report.md`. Verify reruns, sees only the lead, and passes.

### Step 5: Pull request and archive

| Field | Summary |
| --- | --- |
| **Goes in** | A verified change. |
| **Who acts** | Both: the agent pushes and opens the pull request; the merge rule says who merges; who starts the archive is open ([The archive](#the-archive)). |
| **Checks** | `pr` checks word cap, no bare `@`, and breaking footer on `!` titles ([The pull request](#the-pull-request)); agent merge checks green CI, passed verify, closed reviews, and text rules ([The merge](#the-merge)). |
| **Comes out** | The change squash-merged to main, requirements folded into main specs, and change folder archived. |

**What happens:**

Three parts follow, one subsection each: [the pull request](#the-pull-request),
[the archive](#the-archive), and [the merge](#the-merge). The order of subsections is not a time
order: when the archive runs is open.

> [!IMPORTANT]
> **Stops for the owner when:**
> - the pull request is breaking ([The merge](#the-merge));
> - the merge rule makes the merge wait for the owner ([The merge](#the-merge));
> - a review finding on the pull request is still open ([The merge](#the-merge)).

#### The pull request

Nothing is pushed while verify has not passed. After a passed verify, the agent pushes the working
branch on its own with a lease push (`--force-with-lease`, never `--force` or `-f`, never to main)
and opens the pull request. This applies only to a change built through the flow; any other push
needs the owner's ask.

The title uses the repo's commit-title form. The `pr` skill
([`skills/pr/SKILL.md`](skills/pr/SKILL.md)) writes a short body under the project's text rules,
saying only what the diff and title cannot and linking the archived change folder, then gives the
owner the pull request link (noting that the owner merges under the default merge rule).

A *breaking pull request* has `!` in its title; `pr` ends its body with a fenced *breaking-change
footer* stating what broke and how consumers migrate
([`skills/pr/SKILL.md#squash-footer`](skills/pr/SKILL.md#squash-footer)).

> [!NOTE]
> **Optional:** With [tracker issues](#while-the-changes-run), the body ends with a
> `Part of <issue URL>` line. With an [enhancement store](#from-draft-to-delivered), the body
> names the entry line that the change delivers.

> [!NOTE]
> **Optional:** With [owner gates](#owner-gates), nothing is pushed before the result gate ends.

> [!NOTE]
> `pr` states defaults such as its word cap. Labeled points in `## Pull request rules` or
> `## Text rules` replace their own defaults, plain lines override unlabeled defaults, and
> universal flow rules (such as no bare `@name`) always win.

#### The archive

Archiving moves the change folder into the archive and folds its delta specs into the repo's main
specs via OpenSpec's `openspec-archive-change` skill. The archive commit rides the change's own
pull request.

> [!NOTE]
> **Open:** Who starts the archive, and whether it runs before or after the pull request opens, is
> not decided. No step command starts it. Until this is decided, the profile names who starts
> OpenSpec's archive skill, and when.

> [!NOTE]
> **Optional:** A [repo without specs](#a-repo-without-specs) changes the archive.

#### The merge

The project's *merge rule* (`rules.merge` in `i2c.yaml`) says who merges. By default, the owner
merges and the agent merges nothing. When the merge rule allows an agent merge
([`skills/pr/SKILL.md`](skills/pr/SKILL.md)), the agent merges only a pull request it
opened, after every required check is green, verify has passed, every review finding is closed,
and text rules hold, using a plain squash merge that respects branch protection.

By default, whoever merges a breaking pull request passes the breaking-change footer text (without
fence lines) as the squash commit message; `rules.release` may name another way. Squash merging
ensures failing tests commits never reach main.

> [!IMPORTANT]
> **Owner:** A breaking pull request waits for the owner's approval. Another pull request waits
> for the owner when the merge rule says so.

> [!NOTE]
> **Optional:** With [release rules](#release-rules-tied-to-commit-types), the merge rule may let
> the type in the title decide who merges.

> [!NOTE]
> **Example:** The profile runs archive before pushing: `openspec-archive-change` moves the change
> folder and folds the requirement into `openspec/specs/upload/spec.md`. The agent lease-pushes
> `refuse-empty-file-name`, opens `feat(upload): refuse an upload with an empty file name` linking
> the archive, and hands the link to the owner, who squash-merges it under the default merge rule.

### After main

Releases follow the project's release process (`## Release rules`) for tags and publishing. Where
a release tool cuts releases, nobody tags or publishes by hand.

> [!NOTE]
> **Optional:** With [release rules](#release-rules-tied-to-commit-types), the release tool reads
> the merged titles, and opens a release pull request only for a commit whose type cuts a release.

## 3. Other roads

Three kinds of work change the path. Each road says which steps it changes. Tracks needing an
enhancement store or tracker issue live in [chapter 4](#4-optional-parts).

### A small change

A *small change* is a change in one repo with at most two task sections by default. It may take
two shortcuts: the fast path skips step 1, and omitting `## Slices` changes steps 2 to 4.

#### The fast path

The owner starts directly at step 2 with `/idea-to-code:propose`. Before writing anything, propose
runs four read-only checks:

- outcome and done-test each fit in one sentence;
- no owner decision is open;
- at most two task sections;
- no assumption is open.

When one of the first three checks fails, propose writes nothing and points to
`/idea-to-code:explore`. An open assumption stops nothing: propose settles it in a side step (the
side-step callout in [The grill](#the-grill)) and goes on. When the four checks pass, propose asks
one question per distinct seam before writing ([Step 2](#step-2-propose)); an open seam does not
fail the four checks.

#### No Slices section

A small change needs no `## Slices` section and may omit `design.md`. `slice-build` treats each
task section as a slice in order (no `Done when` line), each depending on the previous section by
default. Propose writes the agreed seam on a `Seam:` line directly under `## N.`
([The task sections](#the-task-sections)); if absent, the test writer picks the seam closest to
the public interface and logs it as an assumption. Fix slices in a small change write their four
fields at the top of their new task section. Check scripts and verify must handle changes without
`## Slices`.

### A bug

Where a bug is found decides its road:

- During a build: [A bug found during the build](#a-bug-found-during-the-build).
- In the fix round: [The fix round](#the-fix-round).
- A reported bug: `diagnosing-bugs` ([`skills/diagnosing-bugs/SKILL.md`](skills/diagnosing-bugs/SKILL.md)).

For a reported bug, `diagnosing-bugs` runs a diagnosis loop: redact secrets first, build a red
feedback loop, minimise the repro, rank hypotheses, tag debug logs for one-search cleanup, write a
regression test at a real seam (or report its absence) before the fix, and verify cleanup. Because
it writes loop code, it runs outside read-only steps like explore. As a last resort when a person
must act, the agent writes a capture script for the owner to run and paste back. A bug fix may be
[work outside a change](#work-outside-a-change).

> [!IMPORTANT]
> **Owner:** When no loop can be built, the agent asks one question with three options: access to
> a reproducing environment, a redacted captured artifact, or temporary production instrumentation
> (named as a security trade-off). It forms no hypothesis without a loop, and asks one question if
> redacted output lacks the needed signal.

### Work outside a change

Some work (a bug fix or chore) never becomes a change and uses none of the five steps. One agent
may write both the test and the fix; the two-writer split and test lock apply inside a change
only. `tdd` ([`skills/tdd/SKILL.md`](skills/tdd/SKILL.md)) governs test-first cycles (one seam,
one red test, one minimal fix). Refactoring outside a change belongs to `code-review`
([`skills/code-review/SKILL.md`](skills/code-review/SKILL.md)). Commit rules of
[chapter 1](#1-start-here) still hold, and pushing needs the owner's ask
([The pull request](#the-pull-request)).

> [!IMPORTANT]
> **Owner:** The agent proposes the seams and asks one question per seam, stating what each option
> catches and misses.

## 4. Optional parts

Each part below says when a project needs it, where it joins the path, and how the flow reads
without it. Four smaller optional parts sit in Optional callouts at their steps: the side step and
evidence folder ([The grill](#the-grill)), glossary and decision records ([The grill](#the-grill)),
user stories ([The change folder](#the-change-folder)), and check scripts
([Per slice](#per-slice)).

### An enhancement store

**When a project needs it.** When it designs major cross-repo features before any repo change.
Feature size decides, not merely touching multiple repos or breaking a public contract, so the
design record stays undiluted.

An *enhancement* is a major cross-repo feature designed in the *store* (an OpenSpec store repo) as
one *entry* (an OpenSpec change).

**Where it joins the path.** Questions 1 and 2 of [the track question](#the-track-question); the
entry line in [the change folder](#the-change-folder) proposal and
[pull request](#the-pull-request) body; and tracker repo lists and store corrections
([Opening the issue](#opening-the-issue), [Closing the issue](#closing-the-issue)).

**Without it.** The track question drops its first two questions; proposals name no entry line;
tracker issues have no store correction line and use the project's own repo list.

A person registers the store as an OpenSpec store on each machine (never an agent), and each repo
lists it under `references:` in `openspec/config.yaml` (checked on OpenSpec 2.1.1). If
unregistered, the agent reports it and continues.

#### An entry

One entry is one OpenSpec change in the store with an immutable id. Citations name the reason in
words beside the id, never an id alone or a decision number. Entries stay high level: themes in
design, cross-repo observable SHALL/MUST requirements with scenarios in delta specs, remaining
repos in tasks (order advice, not schedule), and cited dated notes in evidence. Store proposals
omit user stories by default.

> [!NOTE]
> The *proposer*, the person who proposes the entry, owns the proposal word for word. An agent
> drafts it only from what the proposer said, and changes it only on the proposer's instruction.

#### From draft to delivered

An open entry is a *live entry*. Acceptance refuses entries with blocking or answered open
questions. Delivering repo changes name the *entry line* in their proposal and pull request body
(non-delivering proposals say so in the same place); a later store PR ticks the line, and
delivered entries are archived. Store main specs hold delivered behaviour only, changing via
delivery, seeds, store corrections, or purpose fixes. Each project's profile defines its commands
for creating or updating entries.

> [!NOTE]
> **Open:** Whether the track question's test of what makes work an enhancement needs more than
> feature size is not decided, and nothing on the store's side verifies delivery of a live entry
> line. Until decided, step 1's track question stands and the profile says how delivery is checked.

#### Corrections

A *store correction* brings delivered requirements in line with already-shipped behaviour. It
carries no new behaviour and cites only merged changes.

### A tracker issue for several repos

**When a project needs it.** For cross-repo work that is not a major feature (or all cross-repo
work when there is no store). Each repo runs an ordinary change, tied together by one *tracker
issue* in an issue-hosting repo to prevent forgotten repos.

**Where it joins the path.** Open tracker listing at [explore](#the-explore-command), question 3
of [the track question](#the-track-question) and the repo list ([Opening the issue](#opening-the-issue)),
`Part of` in [the pull request](#the-pull-request), links/ticks/close in step 5
([While the changes run](#while-the-changes-run), [Closing the issue](#closing-the-issue)), and
any [store correction](#corrections).

**Without it.** Each repo change stands alone with no repo list, no `Part of` line, and no
cross-repo completion tracking. One-repo projects drop this part entirely.

![The track question, which the owner answers: its three questions in their order, the optional
part that adds each, the track that each yes leads to, and one change in one repo when all are
no.](diagrams/track-question.svg)

*Figure:* The track question with both parts: the questions in their order, and the track that
each yes leads to.

#### Opening the issue

At the end of explore, the agent presents the *repo list* (every affected repo, and every
unaffected repo with a reason) drawn from the project's or store's repo list.

> [!IMPORTANT]
> **Owner:** The owner approves the repo list. Without that approval, the agent opens no issue.

On approval, the agent opens one issue with the project's label and no code, containing an intro
sentence, one unticked line per repo in merge order, a "Not affected" section, and (with a store)
a "Store correction" section. A line naming N repos needs N PR links; a public tracker never names
a private repo; issue text follows the same text rules as PRs.

#### While the changes run

Each repo PR ends with `Part of <issue URL>` (which closes nothing; PRs without a change carry it
in the body only). The issue receives three writes: link when a PR opens, tick when it merges, and
one close. Each write reads the body first and edits only one repo line.

#### Closing the issue

The session merging the last PR closes the issue once every repo line is ticked. If the work made
a store spec wrong, a [store correction](#corrections) is the final line, started immediately
after the last code PR merges, and the issue closes once the correction ships.

### Many repos in one workspace

**When a project needs it.** Several independent repos sit side by side in one workspace and share
the flow, while each repo still works in a [lone clone](#what-a-repo-needs-before-its-first-change).

**Where it joins the path.** Naming the target repo before [step 1](#the-explore-command),
resolving the repo root in [step 3](#before-the-first-slice), and optional root routing commands
([The kit](#the-kit)).

**Without it.** One-repo projects keep only the repo's files/scripts plus the plugin, with no
workspace block and no root command.

The `i2c.yaml` in the folder above the repos may hold the `workspace` block. Its one key,
`workspace.review_tool`, wins over the review tool of each repo at an owner gate. The `i2c.yaml`
of each repo stays complete, so a lone clone runs the same flow.

Nothing that the flow needs may live only at the workspace root. A project with many repos may
keep routing commands of its own: such a command picks the repo, and then starts the plugin's step
command there. Where only a person can start a step command, the routing command names it, and
the owner types it. No step command is locked, so a routing command may start the build command
too ([Steering the build](#steering-the-build)). A routing command at the workspace root is a *root
command*. Everything else lives in the repo or is named there
([The kit in every repo](#the-kit-in-every-repo)). When the target repo is unclear or spans repos,
the agent asks one question; it names the repo before editing and commits from inside it.

#### The kit in every repo

Each repo gets the [kit](#the-kit), its own `i2c.yaml`, and any [text hook](#the-kit) settings.
Skills and step commands arrive via the `idea-to-code` plugin: each person installs it, and in
Claude Code each repo names it in `.claude/settings.json` (in `agy`, install is global and a repo
cannot name the plugin). The plugin carries the
[credit and licence duties](#credit-and-licence-duties). Each repo keeps its own `i2c.yaml`;
a project that wants the files of its repos alike keeps
them alike with a task of its own.

### Release rules tied to commit types

**When a project needs it.** A release tool versions from squash-merged pull request titles.

**Where it joins the path.** Step 5 [merge](#the-merge) and [After main](#after-main).

**Without it.** One merge rule covers every pull request and commit types carry no release
meaning; breaking PR rules still hold.

The title type decides whether a PR cuts a release (for example, `feat` and `fix` do; `chore` and
`test` do not; `rules.release` holds the full list). With `parts.commit_type_releases` off, the
type carries no release meaning. Where `rules.merge` allows, the agent
merges non-releasing PRs under the conditions of [The merge](#the-merge).

> [!IMPORTANT]
> **Owner:** A pull request whose title cuts a release waits for the owner's approval. The owner
> can override this rule (by default, either way for one pull request at a time).

### A repo without specs

**When a project needs it.** A repo whose OpenSpec schema has no specs artifact (for example docs,
config, or content repos): a *repo without specs*.

**Where it joins the path.** Steps 2 to 5, detected automatically (full rules in
[`skills/slice-build/NO-SPECS.md`](skills/slice-build/NO-SPECS.md)).

**Without it.** Every repo has a specs artifact and spec-first tests, or stays outside the flow.

Each slice skips four parts (test writer, red check, tests commit, test-lock check) and runs the
gate, code writer, and one closing commit:

- **Step 2:** no delta specs; Done when lines cover any user stories.
- **Step 3:** one fresh code writer builds from `Delivers` and `Done when` and reports how it
  verified each Done when line; the check command must pass; one commit closes the slice (carrying
  uncommitted change files, never `Tests-For`). By default, bugs in this change's code are fixed
  in that commit and existing tests stay untouched.
- **Step 4:** verify runs the check command as its test command (asking the owner if unconfigured)
  and skips the red check and test lock; user-story checks read Done when lines; the fix round
  skips test-writer parts and writes owner spec/behaviour edits into `design.md` (routing to Fix).
- **Step 5:** archive only moves the change folder.

![The seven parts of a slice in a repo without specs: the gate, the code writer and one commit
run, and the other four parts are skipped.](diagrams/slice-without-specs.svg)

*Figure:* A slice in a repo without specs skips four of its seven parts, and one commit closes it.

`openspec update` restores the sync skill whenever archive or bulk-archive is enabled (OpenSpec
2.1.0); running it in a repo without specs changes nothing.

> [!IMPORTANT]
> **Owner:** By default, a disputed test, or a needed test change, goes straight to the owner,
> because there is no spec to rule by.

> [!NOTE]
> **Open:** A small change in a repo without specs has no Done when line, although this build
> relies on it. Until this is decided, the profile says how the project builds such a change.

### Owner gates

**When a project needs it.** The owner wants to review the plan before build or the verified
change before the PR, only when criteria indicate a look matters.

**Where it joins the path.** Step 2 ([propose](#step-2-propose), *plan gate*), step 3
([before the first slice](#before-the-first-slice)), step 4 ([verify](#step-4-verify), *result
gate*), and step 5 ([the pull request](#the-pull-request)).

**Without it.** No owner gate runs; the owner still decides at every stop on the path.

An *owner gate* is a soft check applied and recorded by `owner-gate`
([`skills/owner-gate/SKILL.md`](skills/owner-gate/SKILL.md)). The `gates` block of `i2c.yaml`
turns each gate on or off (`gates.plan`, `gates.result`), and `parts.review_tool` names the review
tool. The owner can override either gate for a single change.

When a gate is on, the agent evaluates its criteria; if none hold, the gate passes and work
continues. Default criteria (the repo guide may add more):

| Owner gate | The owner looks when |
| --- | --- |
| The plan gate | the plan rests on an assumption; or the change touches a public contract or is breaking |
| The result gate | verify needed a fix round; or the final report names a disputed test, a bug or a stop; or a lead or an Owner finding is still in the report |

The result gate reads `build-report.md` (asking the owner if missing unless another criterion
already triggers review or the repo guide says otherwise) and surfaces every recorded test-lock or
past-commit answer. With an optional *review tool*, the agent opens the change folder (plan gate)
or branch diff (result gate) and waits; without one, it presents a summary in the question form.

> [!IMPORTANT]
> **Owner:** The owner answers with: approve; approve with changes (applied before continuing;
> code/test changes run one more fix round and verify); or change and show again. The agent never
> approves for the owner; while the owner is away, the work waits.

The agent records each gate's outcome in `gates.json` inside the change folder (accepted by
OpenSpec validate and archive on OpenSpec 2.1.1, archived with the change). Build reads it before
the first slice and will not start while an enabled plan gate lacks an outcome; build's first
commit carries `gates.json` (never alone), and after the result gate the agent commits `gates.json`
alone as the gate's commit. Exact JSON fields and allowed values live in
[`skills/owner-gate/SKILL.md#the-record`](skills/owner-gate/SKILL.md#the-record).

## 5. Setting up a project

A project sets up each repo once, before the repo's first change, and answers its profile.

### What a repo needs before its first change

The repo's own files must be enough to run the whole flow in a *lone clone* (cloned outside any
workspace). The setup command, `/idea-to-code:setup`, sets up a repo in both harnesses: it runs
each step of the setup that an agent can run, asks each choice of the project one question per
message, and writes the answers to `i2c.yaml` at the root of the repo. It asks before a step that
changes the machine, and it makes no commit. A step command stops in a repo with no `i2c.yaml`, and
names the setup command. The flow needs `python3` with the YAML parser PyYAML, because each step
command runs the check script of `i2c.yaml` at its start. The install and update commands of the
plugin for both Claude Code and `agy` live in [`README.md`](README.md#set-up).

#### OpenSpec

The repo pins one OpenSpec version and fails its check command if the installed version differs.
Outside CI, `openspec update` prints an upgrade command (OpenSpec 2.1.0) that agents never run.
The pinned binary reaches the shell through direnv (`.envrc` with `PATH_add`): starting Claude
Code or `agy` from a direnv-loaded shell puts the pin on the PATH in both tools, without any
session-start hook.

`openspec/config.yaml` holds the schema, `references:` (with an enhancement store), `context:`,
artifact `rules:` (`design` asks for `## Slices`, `tasks` asks for one task section per slice,
`proposal` asks for `## User stories` where used), and `operations:` guidance (worded so it does
not clash with slice commits). Config text points only inside the repo; see
[`examples/openspec-config.yaml`](examples/openspec-config.yaml).

A *config check* in the repo's [check command](#the-repos-own-files) refuses an unparseable
config, an unknown artifact key under `rules`, or a non-plain-text rule (`openspec validate` does
not replace it).

Three OpenSpec tool facts govern setup:

- `operations` accepts only `apply` and `archive` (`operations.verify` is dropped; OpenSpec 1.17.0
  and 2.1.0).
- `openspec instructions apply --json` carries `context` and apply guidance (also run by generated
  verify); `rules` reach only each artifact's own instructions (OpenSpec 1.17.0 and 2.1.0).
- `openspec update` writes generated skills under `.agents/skills/` and links them into the
  agent's skill folder, wiping hand edits (OpenSpec 2.1.0). Never hand-edit a generated skill;
  commit `.agents/skills/` and its links so a lone clone works.

#### Steering verify

The repo owns `openspec/verify.md` ([The verify rules file](#the-verify-rules-file); example in
[`examples/verify.md`](examples/verify.md)). Because OpenSpec's generated verify skill does not
name it (and `context:` can be truncated), the repo guide holds this fixed guard line:

```text
A verify run on an OpenSpec change also applies `openspec/verify.md`, because the generated verify skill does not name that file.
```

> [!NOTE]
> **Open:** OpenSpec's workflow list is set per machine. On a machine whose list lacks verify,
> `openspec update` deletes the verify skill (OpenSpec 2.1.0), and the verify command stops.
> Until decided, the profile records how the project manages the workflow list.

OpenSpec's default `core` profile writes only six skills (omitting `openspec-new-change`,
`openspec-continue-change`, and `openspec-verify-change`); [`README.md`](README.md#set-up) sets
the custom profile with all twelve workflows before `openspec init` (checked on OpenSpec 2.1.1).

#### Steering the build

`/idea-to-code:build <change>` (typed or loaded on a request in words or go-ahead) runs change
selection, the plan gate, and branch setup before `slice-build`. No step command is locked.
Because OpenSpec's `openspec-apply-change` runs a task loop without tests first, the repo guide
holds this fixed guard line (mirrored in `operations.apply`):

```text
A request in words to build, apply or implement an OpenSpec change, or to work through its tasks, loads `idea-to-code:build` and never `openspec-apply-change`.
```

#### The repo's own files

The repo also carries:

- the repo guide (`AGENTS.md`, else `CLAUDE.md`; for Claude Code add a one-line `@AGENTS.md`
  `CLAUDE.md` when the guide is `AGENTS.md`, while `agy` reads `AGENTS.md` directly);
- `i2c.yaml`, the *project config*: the switch of each optional part and the review tool
  (`parts`), the owner gates (`gates`), the commands (`commands`) and the rules of the project
  (`rules`: commit, release, pull request, merge, decision records, written standards). Absent
  keys of `commands` and `rules` use skill defaults. Example with every key:
  [`examples/i2c.yaml`](examples/i2c.yaml);
- the `## Text rules` section of the repo guide (`Attribution:`, `Mentions:`), which stays there
  because a harness loads only the repo guide at session start. The value `none` is refused on
  `Mentions:`, `rules.release.tags` and `rules.release.publishing` (default bans), prompting the
  owner to write a rule, remove the point, or stop. Template:
  [`examples/project-rules.md`](examples/project-rules.md);
- written standards ([The verify rules file](#the-verify-rules-file));
- a *check command* (`commands.check`, run by `commit` before every non-tests commit) and a test
  command (`commands.test`);
- where used, a glossary and an ADR folder or a decision home ([The grill](#the-grill)).

#### The kit

The *kit* is what a repo carries or names so the whole flow runs in a lone clone:

- the kit skills ([The skills](#the-skills)), the four step commands and the setup command,
  installed via the `idea-to-code` plugin (in Claude Code, named per repo in
  `.claude/settings.json` and installed via `/plugin` or `claude plugin`, updated via
  `claude plugin update`; in `agy`, installed globally via `agy plugin install` with no per-repo
  file, and updated by uninstalling and reinstalling; full commands in
  [`README.md`](README.md#set-up));
- `openspec/verify.md` with the verify guard line ([Steering verify](#steering-verify)) and the
  build guard line ([Steering the build](#steering-the-build));
- the config check script ([OpenSpec](#openspec)), plus optional check scripts
  ([Per slice](#per-slice)) and an optional *text hook* blocking rule-breaking commit/PR text.

Each step command adds what the flow needs at its step. The four step commands and the setup
command ship in the plugin: `/idea-to-code:explore`, `/idea-to-code:propose`,
`/idea-to-code:build`, `/idea-to-code:verify` and `/idea-to-code:setup`. A repo carries no command
file. A step command is always written in full, because Claude Code has a command of its own named
`verify`.

### The skills

The skills hold the exact rules agents run (method and defaults; project rules stay in the repo).
In the Origin column: *adapted* means adapted from Matt Pocock's AI Hero skills; *own* means
written for this flow; *OpenSpec* means generated by OpenSpec; *upstream, not shipped* means
installed from
[upstream](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/improve-codebase-architecture).

| Skill | Job | Step | Origin |
| --- | --- | --- | --- |
| `grilling` | Runs the grill; holds the question form. | 1, every stop | adapted |
| `research` | Settles a fact from primary sources, in a cited note. | 1, 2, side step | adapted |
| `prototype` | Settles a design question with throwaway code. | 1, 2, side step | adapted |
| `domain-modeling` | Writes a term or a decision record, on the owner's yes. | 1 | adapted |
| `codebase-design` | A reference: the words for deep modules and seams. | 1, 3 | adapted |
| `slice-build` | Builds a change slice by slice, tests first; runs the fix round. | 3, 4 | own |
| `tdd` | The rules for good tests and the red-green loop. | 3, outside a change | adapted |
| `diagnosing-bugs` | A diagnosis loop for hard bugs and performance regressions. | 3, a bug | adapted |
| `commit` | The rules for every commit. | every commit | own |
| `code-review` | Reviews the diff against written standards and smells. | 4, outside a change | adapted |
| `pr` | Writes the pull request body and the breaking footer. | 5 | adapted |
| `owner-gate` | Applies the two owner gates, and records the outcome. | 2 to 5, with owner gates | own |
| `improve-codebase-architecture` | Finds modules to deepen. | before 2 | upstream, not shipped |
| The four step commands | Start explore, propose, build and verify. | 1 to 4 | own |
| The setup command | Sets up a repo, and writes the choices of the project to `i2c.yaml`. | before 1 | own |
| OpenSpec's generated skills | Explore; write, check and archive the change files. | 1, 2, 4, 5 | OpenSpec |

OpenSpec's generated skills on the path are `openspec-explore`, `openspec-propose`,
`openspec-new-change`, `openspec-continue-change`, `openspec-update-change`,
`openspec-verify-change` and `openspec-archive-change` (checked on OpenSpec 2.1.1).

The kit skills are `slice-build` and the skills it loads (`tdd`, `grilling`, `commit`,
`diagnosing-bugs`, `codebase-design`, `owner-gate`, `code-review`, `domain-modeling`, `pr`,
`prototype`, `research`). `improve-codebase-architecture` is installed from upstream if wanted.

The plugin `idea-to-code` holds twelve method skills, four step commands and the setup command
([The kit](#the-kit), [The kit in every repo](#the-kit-in-every-repo)). In the plugin, a skill's
full name starts with the plugin's name, for example `idea-to-code:commit`. This document uses the
short names. With the plugin, a short skill name in prose means the plugin's skill. An instruction
to load a skill then uses the full name, `idea-to-code:<skill>`. Claude Code ships a skill of its
own named `code-review`, so the short name `code-review` loads that skill and not the plugin's.
Claude Code also ships skills of its own named `verify`, `commit` and `pr` (checked on Claude Code
2.1.331), so those short names load Claude Code's skill in the same way.

Local replacements for upstream skills: `implement` becomes `slice-build`; `grill-with-docs`
becomes `grilling` and `domain-modeling`; `wayfinder` becomes an enhancement store entry where
used; `triage` is removed; `retro` is not part of the path.

#### Credit and licence duties

Most skills come from Matt Pocock's AI Hero skills,
[github.com/mattpocock/skills](https://github.com/mattpocock/skills). OpenSpec is the npm package
`@fission-ai/openspec`. The plugin (and any manual copy of the skill files) keeps three duties:

- keep the full upstream MIT licence text in the licence file;
- name the upstream source and commit in [`skills/CREDITS.md`](skills/CREDITS.md);
- record every local change in the credits table so upstream updates can be merged by hand.

Any skill copying a third-party part carries its own credits file and licence (`pr` carries the
HumanLayer MIT licence beside the upstream licence).

### The project's profile

A profile holds one project's answers while adopting the flow: chosen optional parts, names,
commands, paths, merge rule, handling of Open points, build state, and decision log. A new project
copies [the profile template](profiles/TEMPLATE.md) into its repo and answers it.

A profile is a temporary plan, not a lasting file: every answer goes into the repo files that
skills read (`i2c.yaml`, the repo guide, the OpenSpec config), no skill reads the profile, and the
project deletes it once adoption is complete.
