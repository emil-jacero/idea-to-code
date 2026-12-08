# Phase 1: Idea

Idea turns an idea into a written, checked change, and parks it for the build. The owner starts it
with the idea command, `/idea-to-code:idea`
([`skills/idea/SKILL.md`](../../skills/idea/SKILL.md)). An idea, in the owner's own words, goes in.
A change folder comes out, committed on the change's own branch, with the decisions in its question
ledger. The ledger and the run folder are rules of every phase, in the overview:
[The ledger](README.md#the-ledger) and [The run folder](README.md#the-run-folder).

The phase has two parts and no stop between them. First the *grill* settles every decision, and
writes only the run folder. When the grill's stop rule ends the questions, the *write stage*
starts in the same session ([`skills/idea/WRITE.md`](../../skills/idea/WRITE.md)). It plans only
and writes no project code. The owner acts at each question of the grill, and at the plan gate when
its criteria hold ([Owner gates](optional-parts.md#owner-gates), on by default).

The stages follow, and the overview lists the stages of every phase
([The phases and their stages](README.md#the-phases-and-their-stages)).

1. [Stage 1: Intake](#stage-1-intake)
2. [Stage 2: Facts](#stage-2-facts)
3. [Stage 3: Decisions](#stage-3-decisions)
4. [Stage 4: Test design](#stage-4-test-design)
5. [Stage 5: Side work](#stage-5-side-work)
6. [Stage 6: Change design](#stage-6-change-design)
7. [Stage 7: Open points and records](#stage-7-open-points-and-records)
8. [Stage 8: Checks and gate](#stage-8-checks-and-gate)

![Idea stages](../../diagrams/idea-stages.svg)

## Stage 1: Intake

| | |
| --- | --- |
| Runs | Always |
| Goes in | An idea, in the owner's own words; or the name of a run to resume, or of a written change to refine. |
| Who acts | The agent. |
| Checks | The fresh-base check. |
| Comes out | A started run: the run folder, with the event `started` in its `run.yaml`. |
| Stops for the owner | When the run is in work: one question, go on or stop. |

1. The idea command routes its input: an idea or a topic goes to the facts and the grill, a design
   question to the design-question step ([Stage 2](#stage-2-facts)), a run name resumes the run, a
   change name is a refine, and no input picks the run
   ([The idea command](#the-idea-command)).
2. Optional: With tracker issues ([A tracker issue for several
   repos](optional-parts.md#a-tracker-issue-for-several-repos)), the agent first lists the open
   ones. With many repos ([Many repos in one workspace](optional-parts.md#many-repos-in-one-workspace)),
   the session first names the repo it works in.
3. The agent reads the repo guide, the files that it names and the repo's OpenSpec config
   ([The rules of every phase](README.md#the-rules-of-every-phase)).
4. The agent runs the fresh-base check
   ([`CHECKS.md`, Fresh base](../../skills/slice-build/CHECKS.md#fresh-base)).
5. The agent starts the run in its run folder ([The run folder](README.md#the-run-folder)). If the
   last event of the run is `started`, it asks the owner one question first: go on, or stop.
6. If the input names a written change: the phase is a refine ([Refine a written
   change](#refine-a-written-change)).

### The idea command

The idea command runs OpenSpec's generated `openspec-propose` skill at the write stage, and its
`openspec-explore` skill only for a design question. It layers on the grill, the question form, the
question ledger and the hand-offs to side steps and record files. It does so outside the generated
skills ([OpenSpec](setup.md#openspec) says why).

> [!NOTE]
> OpenSpec's generated explore skill lets the session write change files when the owner confirms
> (checked on OpenSpec 2.1.1). The flow does not use that permission: only the write stage writes
> the change. On the design-question route, the owner's request to capture the talk as a change
> starts the write stage.

`improve-codebase-architecture` is another way in: an
[upstream skill](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/improve-codebase-architecture)
that the plugin does not ship. It asks the owner which module to deepen and runs `grilling` on it;
the flow counts that grill as the grill of this phase.

### Refine a written change

`/idea-to-code:idea <change>` on a written change is a *refine*: a new pass of this phase on a
change that waits, parked or not, or on a part-built change after a build stopped on a design flaw.
It keeps each closed slice, rewrites the open ones, and puts the trailer `Refine-Of: S<n>` on its
plan commit; the resumed build treats the tests commits of open slices below it as void. A finding
of verify is no refine: the fix round is its road ([The fix round](verify.md#the-fix-round)).
The refine appends `started` to the run folder named after the change, reads the ledger in the
change folder, checks each claim again, and opens one grill
entry for a claim whose mark changed ([The ledger](README.md#the-ledger)). It reopens the grill
only for the owner's new input and each open entry, rewrites the change files, commits them on the
change's own branch and applies the plan gate again
([`skills/idea/SKILL.md`](../../skills/idea/SKILL.md)).

## Stage 2: Facts

| | |
| --- | --- |
| Runs | Always |
| Goes in | The idea and the repo: its code, tests, docs and specs. |
| Who acts | The agent. |
| Checks | No script check. Each fact is checked at its source or by running it. |
| Comes out | The claims in the question ledger: each fact that the design rests on. |
| Stops for the owner | When the idea is a design question. |

1. The agent checks facts first, before it asks the first question
   ([Who does what](README.md#who-does-what)).
2. It searches every spec for affected behaviour and workflow rules (requirements with never,
   only, must, always or no).
3. It verifies every claim in an issue or report.
4. It records each fact that the design rests on as a claim in the question ledger, before the
   first question ([The ledger](README.md#the-ledger)).
5. If the idea resumes a run: it checks each claim again. A changed mark opens one entry in the
   grill of the session; it stops nothing.
6. If the idea is a design question: the agent loads the repo's `openspec-explore` skill, presents
   the design and stops (below).

> [!IMPORTANT]
> **Owner:** A design question is an idea of the form "how do we make X possible". For one, the
> agent presents the researched design with its recommendation, the open questions and one proposed
> next step, and stops. No change folder, enhancement entry ([An enhancement
> store](optional-parts.md#an-enhancement-store)), branch or pull request comes before the owner
> approves the design.

## Stage 3: Decisions

| | |
| --- | --- |
| Runs | Always |
| Goes in | The facts and the claims. |
| Who acts | Both: the agent asks; the owner decides. |
| Checks | No script check. The grill's stop rule ends the questions ([The grill](#the-grill)). |
| Comes out | Decisions in the question ledger, and the work on a track. |
| Stops for the owner | Each question of the grill. |

1. The grill asks the owner one question per message, or one Inbox message per round with
   Plannotator on, in the question form
   ([How the agent asks a question](README.md#how-the-agent-asks-a-question)).
2. The agent writes each question to the ledger before it asks, and records the answer and each
   agent choice after it ([The ledger](README.md#the-ledger)).
3. Optional: Where an optional part adds tracks, the agent asks the track question
   ([The track question](#the-track-question)).
4. The grill stops when no open decision remains ([The grill](#the-grill)). A small change that is
   decided gets the same grill with no question: the facts, the claims and the seams are still
   written.

> [!IMPORTANT]
> **Stops for the owner when** the grill asks a question.

### The grill

The *grill* is the run of questions in this phase. Facts come first
([Who does what](README.md#who-does-what)). Then `grilling`
([`skills/grilling/SKILL.md`](../../skills/grilling/SKILL.md)) asks one decision per question,
skipping any question that cannot change the outcome. Among questions whose prerequisites are
answered, it asks first the one that opens the most other questions, across three *scopes*:
product, then architecture, then program design. Program design is asked only when two real options
exist and no written rule settles it; otherwise the agent decides and logs the choice. All five
kinds of owner decision are always asked. After decisions fix what is built, it asks the *seams*
([Stage 4: Test design](#stage-4-test-design)).

Every decision is recorded as the owner's answer, delegated ("You decide"), or the agent's
assumption; an open assumption is never recorded as settled. The grill stops when no open decision
remains. After two exchanges with nothing settled, it stops and names the blocker: a missing fact
(the agent finds it), options nobody likes (the agent finds new ones), or an unready decision (the
agent offers "decide later"). The write stage starts only when the ledger tool reports the ledger
settled ([The ledger](README.md#the-ledger)); an open entry sends the session back to the
grill.

### The track question

The *track question* puts the work on a *track*. Without an optional part that adds tracks, there
is only one track (one change in one repo), so the agent skips the question.

> [!NOTE]
> **Optional:** An enhancement store ([An enhancement
> store](optional-parts.md#an-enhancement-store)) adds questions 1 and 2 here, and tracker issues
> ([A tracker issue for several repos](optional-parts.md#a-tracker-issue-for-several-repos)) add
> question 3. A project asks only the questions of the parts it has, in this order:
>
> 1. Does the work deliver a line of a live entry? Yes: it goes through that entry ([An enhancement
>    store](optional-parts.md#an-enhancement-store)).
> 2. Is it a major feature? Yes: it becomes an enhancement in the store (same part).
> 3. Does it touch several repos? Yes: one tracker issue ties one change per repo ([A tracker issue
>    for several repos](optional-parts.md#a-tracker-issue-for-several-repos)).
>
> All no: one change in one repo.

> [!IMPORTANT]
> **Owner:** Where an optional part adds tracks, the owner answers the track question in the
> question form, with the agent's recommended track.

> [!NOTE]
> **Example:** The owner's idea: "An upload with an empty file name should be refused." The agent
> looks up two facts: the handler stores such a file and answers 201, and existing errors name
> their field. It asks three questions, one per message: the refusal text (A: 400 with `filename
> must not be empty`), whether whitespace counts as empty (A: yes), and the test seam (A: `POST
> /files`). With no optional tracks, the work is one change in `upload-service`, and the three
> entries stand in the question ledger.

## Stage 4: Test design

| | |
| --- | --- |
| Runs | Always |
| Goes in | The decisions that fix what is built. |
| Who acts | Both: the agent proposes the seams; the owner decides. |
| Checks | No script check. |
| Comes out | One agreed seam per distinct seam, a seam for each slice, and the behaviours as requirements with scenarios. |
| Stops for the owner | A seam is open: one question per distinct seam, in the grill or before the write. |

1. After decisions fix what is built, the grill asks the *seams* (the public interface where a
   slice's tests go), one question per distinct seam, stating what each option catches and misses
   ([`skills/grilling/SEAM.md`](../../skills/grilling/SEAM.md)). The agent records each agreed
   seam in the ledger. The owner agrees every seam before the change is written.
2. If a seam is still open when the write starts, the session asks it before it writes.
3. The agent states each behaviour of the change as a requirement with WHEN/THEN scenarios, in the
   delta specs ([The change folder](#the-change-folder)).
4. The agent gives each slice its `Seam` and its `Done when` line, which needs a test too unless it
   only restates that the delivered scenarios pass ([The Slices section](#the-slices-section)).
5. If a slice only adds tests for behaviour that exists: its `Delivers:` line starts with
   `Tests only:`, a *tests-only slice*, so that the build runs a break check in place of the red
   check.
6. Later, in the build, a fresh test writer loads `tdd`
   ([`skills/tdd/SKILL.md`](../../skills/tdd/SKILL.md)) and writes tests at the slice's Seam
   ([Stage 3: Tests first of build](build.md#stage-3-tests-first)).

> [!IMPORTANT]
> **Stops for the owner when** a seam is open: one question per distinct seam.

> [!NOTE]
> **Open:** The flow has no test strategy yet. This phase settles where the tests go (the seam)
> and what they show (the scenarios and the Done when line); how to test sits in the `tdd` skill,
> which the test writer loads in the build. Until a test strategy is decided, the flow works with
> these steps.

## Stage 5: Side work

| | |
| --- | --- |
| Runs | Only when an open assumption needs a side step, the grill settles a new term or an architectural decision, or a reported bug needs a diagnosis loop |
| Goes in | An open assumption, a settled term or decision, or a reported bug. |
| Who acts | The agent; the owner drives logic demos and UI prototypes and answers the capture question. |
| Checks | No script check. |
| Comes out | The folder of each side step, its finding in the ledger, and captures in `captures/` of the run folder. |
| Stops for the owner | The capture question. |

1. If only running code or a wider search can settle an open assumption: the agent runs a side
   step apart from the phase ([The side step](#the-side-step)), and records its finding in the
   ledger.
2. If the grill settles a new term or an architectural decision: `domain-modeling` asks the
   capture question, and on the owner's yes writes a capture
   ([Glossary and decision records](#glossary-and-decision-records)).
3. If a reported bug needs a diagnosis loop: `diagnosing-bugs`
   ([`skills/diagnosing-bugs/SKILL.md`](../../skills/diagnosing-bugs/SKILL.md)) runs apart from
   the phase, because it writes loop code ([A bug](other-roads.md#a-bug)).

### The side step

> [!NOTE]
> **Optional:** The side step. When only running code or a wider search can settle an open
> assumption, the phase runs a *side step* apart from it, never inside it: a throwaway prototype
> ([`skills/prototype/SKILL.md`](../../skills/prototype/SKILL.md)) or primary-source research
> ([`skills/research/SKILL.md`](../../skills/research/SKILL.md)). Research may run in the
> background, several at once; owner-driven logic demos and UI prototypes run in the foreground,
> one at a time. The side step commits nothing and writes no ledger entry: the agent records the
> finding, appending a replacement entry if a finding in the write stage overturns a settled one.
>
> Before starting a side step, the agent creates and names its folder so two side steps never
> share one. A kept side step that settles an entry or claim lives in the *evidence folder*
> `evidence/<nn>-<name>/` beside the ledger (in the run folder until the write stage moves the
> ledger, and in the change folder after that). Other side steps sit in `scratch/<name>/` of the
> run folder. Prototype files never become product code; the design cites the folder. Outside a
> run, research writes to `<home>/.i2c/research/<project>/<name>/` outside the repo.

### Glossary and decision records

> [!NOTE]
> **Optional:** Glossary and decision records. When the grill settles a new term or an
> architectural decision, `domain-modeling`
> ([`skills/domain-modeling/SKILL.md`](../../skills/domain-modeling/SKILL.md)) asks the *capture
> question* and, on the owner's yes, writes a *capture* in `captures/` of the run folder (its
> first line names the target repo file). The write stage writes each capture into that file and
> assigns ADR numbers there so concurrent runs never collide, making them readable by later
> sub-agents. A capture waits only while the write stage can still write it; later, and outside a run,
> the skill writes the repo file immediately. Terms go into the repo's *glossary* and ship in the
> same pull request as their backing spec or code.
>
> A *decision record* (an ADR, as https://adr.github.io/ and Nygard define it; format in
> [`skills/domain-modeling/ADR-FORMAT.md`](../../skills/domain-modeling/ADR-FORMAT.md)) is offered
> only for an owner's answer to an architecture question that changes a named quality attribute,
> binds the system or a core component, meets a significance criterion, and chose among real
> options. One ADR holds one decision; once on main, a larger change supersedes it with a new ADR.
> Repos without an ADR folder use the *decision home* named in `rules.decision_records` of
> `i2c.yaml`; agents never create the ADR folder. Cross-repo decisions belong in the store or
> tracker, not an ADR
> ([An enhancement store](optional-parts.md#an-enhancement-store) and
> [A tracker issue for several repos](optional-parts.md#a-tracker-issue-for-several-repos)).
>
> The plan commit holds the change folder and the files that the write stage wrote from captures,
> so a term or decision record that the grill captured is on the pushed branch of a parked change. When the phase ends with no change,
> captures stay in the run folder.

## Stage 6: Change design

| | |
| --- | --- |
| Runs | Always |
| Goes in | The settled ledger: the decisions, the claims and the seams. |
| Who acts | The agent. |
| Checks | The ledger tool's `settled` command, before the first file is written. |
| Comes out | The change's own branch, and the change folder: proposal, delta specs, design with its Slices section, and tasks. |
| Stops for the owner | None |

1. The agent asks the ledger tool whether the ledger is settled. On an open entry it writes no
   file and goes back to the grill. It checks the claims once more; a changed mark goes back to
   the grill too.
2. The agent creates or switches to the branch named after the change, unless the repo's apply
   guidance names another form, and never commits on the default branch. The build takes this
   branch as its working branch ([Stage 2: Set-up of build](build.md#stage-2-set-up)).
3. The agent searches every spec for affected behaviour or workflow rules, also in specs that the
   decisions do not name, so that every broken requirement gets a delta.
4. For each requirement that the change modifies, the agent adds one claim with the spec file as
   its source. A modified requirement replaces the whole text at the archive, so a changed source
   shows a delta written on old text.
5. The agent writes the change folder following the repo's artifact rules
   ([OpenSpec](setup.md#openspec)): the proposal, the delta specs, `design.md` and `tasks.md`
   ([The change folder](#the-change-folder)).
6. The agent ends `design.md` with the `## Slices` section ([The Slices section](#the-slices-section)).
7. The agent writes one task section per slice ([The task sections](#the-task-sections)).

### The change folder

The *change folder* sits at `openspec/changes/<name>/` and holds:

- `proposal.md`: why the change exists and what it changes.
- Delta specs (`specs/<capability>/spec.md`): ADDED, MODIFIED or REMOVED requirements using SHALL
  or MUST with WHEN/THEN scenarios; archive folds them into the repo's *main specs* (delivered
  behaviour only).
- `design.md`: the design, including `## Slices` ([The Slices section](#the-slices-section)).
- `tasks.md`: one task section per slice ([The task sections](#the-task-sections)).
- `evidence/<nn>-<name>/`: present only when a side step ran ([The side step](#the-side-step)).
- `questions.yaml`: the question ledger ([The ledger](README.md#the-ledger)).

> [!NOTE]
> **Optional:** User stories. `proposal.md` holds a `## User stories` list (at most about seven
> lines by default, `As a <actor>, I want <feature>, so that <benefit>`). Changes with no
> user-visible behaviour write none. Verify then runs the *user-story check* to ensure a
> requirement covers each story.

> [!NOTE]
> **Optional:** With an enhancement store ([An enhancement
> store](optional-parts.md#an-enhancement-store)), the proposal names the entry line that the change
> delivers.

> [!NOTE]
> **Open:** One split is tentative: OpenSpec's generated skills keep writing the change files, and
> the kit skills ([The kit](setup.md#the-kit)) give them input and check them. Until it is
> settled, a project works with that split.

### The Slices section

The `## Slices` section of `design.md` holds one *slice block* per slice, headed
`### S<n>: <name>`, with four fields:

- `Delivers`: what the slice delivers, such as the scenarios it makes true.
- `Seam`: the public interface where the slice's tests go, agreed with the owner.
- `Depends on`: the slices it needs first, or "none".
- `Done when`: when the slice is done. This *Done when line* needs a test too unless it only
  restates that the delivered scenarios pass.

Every slice is a real slice; a try-out is the side step's job.

### The task sections

A *task section* is one `## N.` section of `tasks.md`. Section N holds every task of slice SN and
nothing else. The slice's code commit ticks its boxes
([Stage 4: Code of build](build.md#stage-4-code)).

> [!NOTE]
> Put any extra line of a task section directly under its `## N.` heading: a line there is safe
> (OpenSpec 1.17.0 and 2.1.0). A plain paragraph line right after a checkbox line is glued onto
> that task (OpenSpec 2.1.0). OpenSpec's validate warns, and with `--strict` fails, when a task id
> does not match its section number or when ids repeat (built-in schema `spec-driven`, OpenSpec
> 1.17.0 and 2.1.0).

> [!NOTE]
> **Example:** The write stage creates the branch `refuse-empty-file-name` and writes
> `openspec/changes/refuse-empty-file-name/` (no evidence folder) with one slice and its task
> section; the slice check script passes. The delta spec, slice block and task section:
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
> // tasks.md
> ## 1. Refuse an empty file name
> - [ ] 1.1 Check the file name in the upload handler
> - [ ] 1.2 Answer 400 with an error that names `filename`
> ```

## Stage 7: Open points and records

| | |
| --- | --- |
| Runs | Always |
| Goes in | The change folder, the question ledger, the evidence folders and the captures of the run folder. |
| Who acts | The agent; the owner answers an open owner decision. |
| Checks | No script check. |
| Comes out | The ledger and the kept evidence folders in the change folder; each capture written into its repo file. |
| Stops for the owner | A change of the same name exists; an owner decision is open. |

1. If a change of the same name exists (and the input does not name it as a refine): the agent
   asks the owner. If an owner decision is open: the agent asks it as one question.
2. If an assumption is open: the agent settles it in a side step and goes on
   ([The side step](#the-side-step)).
3. The agent renames the run folder to the change name, and moves the question ledger and the kept
   evidence folders into the change folder ([The run folder](README.md#the-run-folder)). It
   records any new choices in the ledger.
4. The agent writes each capture of the run into its repo file
   ([Glossary and decision records](#glossary-and-decision-records)).

> [!IMPORTANT]
> **Stops for the owner when** a change of the same name exists, or an owner decision is open
> (the agent asks it as one question).

## Stage 8: Checks and gate

| | |
| --- | --- |
| Runs | Always |
| Goes in | The written change folder. |
| Who acts | The agent; the owner at the plan gate when its criteria hold. |
| Checks | OpenSpec's validate; the *slice check* script where it is configured; the ledger lint, which finds ledger ids in the change files; the plan gate. |
| Comes out | The plan commit, a pushed branch with a draft pull request, and the change, built next or parked. |
| Stops for the owner | Optional: at the plan gate, when its criteria hold. |

1. The agent runs OpenSpec's validate.
2. Optional: The agent runs the configured slice check script (the check scripts callout of
   [Stage 3: Tests first of build](build.md#stage-3-tests-first)).
3. The agent runs the ledger lint on the change folder. It lists each ledger id that stands in a
   change file, and the agent corrects each hit. Change files name no option letter, step number
   or decision number either, and each decision in `design.md` stands under a `###` title with a
   plain explanation of what it is, why, and what was not chosen.
4. The agent commits the change folder on the change's own branch. This *plan commit* holds the
   change folder and the files that the write stage wrote from captures.
5. Optional: With owner gates ([Owner gates](optional-parts.md#owner-gates)), the plan gate
   reviews the diff of the plan commits, and may stop for the owner. A change that the owner asks
   for there is a further commit.
6. When the plan gate has its outcome, at every outcome and every autonomy, the session pushes the
   branch and opens a *draft pull request* that holds only the change folder and the files
   written from captures
   ([`skills/owner-gate/SKILL.md`](../../skills/owner-gate/SKILL.md)). The push is the exception
   to the rule that nothing is pushed before the result gate has its outcome. On a refine of a
   part-built change (the branch holds the code commit of a closed slice), the session pushes
   nothing and opens no second pull request: the draft of the first plan gate stays, the build
   resumes, and Ship pushes the branch after the result gate.
7. At `run`, the gate carries one question beside its review: build now, or park. An unanswered
   question counts as build now. A *parked change* stays on its pushed branch with its draft pull
   request, starts no build, and waits for any session to pick it up
   ([`AUTONOMY.md`](../../skills/grilling/AUTONOMY.md)). At `step`, the phase ends by naming
   `/idea-to-code:build <change>` and starts nothing.
8. The agent appends `ended` to `run.yaml`, reports the change and names the next phase, build.

> [!NOTE]
> The slice check has no by-hand form, and OpenSpec's validate never reads `design.md` (OpenSpec
> 1.17.0 and 2.1.0). Without check scripts, no Slices form check runs in this phase.
