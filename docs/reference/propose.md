# Phase 2: Propose

Propose writes the change folder for work that is decided. The propose command,
`/idea-to-code:propose` ([`skills/propose/SKILL.md`](../../skills/propose/SKILL.md)), runs
OpenSpec's `openspec-propose` skill. It plans only and writes no code. The decisions of explore go
in, from the question ledger ([The ledger](README.md#the-ledger)). Propose reads them from the file,
so it runs in the explore session or a new one, or it starts here on the fast path ([The fast
path](other-roads.md#the-fast-path)). A change folder comes out, which states what must be true,
slice by slice.

The agent writes the change folder. The owner acts only on a condition: at the plan gate when its
criteria hold ([Owner gates](optional-parts.md#owner-gates), on by default), or on an open
decision, an open seam or another stop of a stage below.

The stages of this phase follow, and the overview lists the stages of every phase
([The phases and their stages](README.md#the-phases-and-their-stages)).

1. [Stage 1: Intake](#stage-1-intake)
2. [Stage 2: Test design](#stage-2-test-design)
3. [Stage 3: Change design](#stage-3-change-design)
4. [Stage 4: Open points and records](#stage-4-open-points-and-records)
5. [Stage 5: Checks and gate](#stage-5-checks-and-gate)

![Propose stages](../../diagrams/propose-stages.svg)

## Stage 1: Intake

| | |
| --- | --- |
| Runs | Always |
| Goes in | The decisions in the question ledger, or the owner's request on the fast path. |
| Who acts | The agent. |
| Checks | The fresh-base check; the re-check of the claims; four read-only checks on the fast path. |
| Comes out | The decisions read from the ledger, with their claims still true. |
| Stops for the owner | On the fast path, when one of its first three checks fails; when a change of the same name already exists; when the mark of a claim changed. |

1. The propose command starts propose and runs OpenSpec's `openspec-propose` skill.
2. The agent runs the fresh-base check
   ([`CHECKS.md`, Fresh base](../../skills/slice-build/CHECKS.md#fresh-base)).
3. The agent reads the decisions from the question ledger.
4. The agent re-checks each claim of the ledger when its source file changed since the commit it
   was read at, or every time when git does not track the file. A changed mark stops propose and
   sends the owner back to explore ([The ledger](README.md#the-ledger)).
5. If propose starts on the fast path: before it writes anything, it runs four read-only checks.
   When one of the first three fails, propose writes nothing and points to
   `/idea-to-code:explore` ([The fast path](other-roads.md#the-fast-path)).
6. If a change of the same name already exists: propose stops for the owner.

> [!IMPORTANT]
> **Stops for the owner when:**
> - on the fast path, one of its first three checks fails ([The fast
>   path](other-roads.md#the-fast-path));
> - a change of the same name already exists.

## Stage 2: Test design

| | |
| --- | --- |
| Runs | Always |
| Goes in | The decisions and the seams agreed in explore. |
| Who acts | The agent; the owner answers each open seam. |
| Checks | No script check. |
| Comes out | A seam for each slice, and the behaviours as requirements with scenarios. |
| Stops for the owner | A seam is still open: one question per distinct seam, before writing, also on the fast path. |

1. If a seam is still open: propose asks one question per distinct seam before it writes, also on
   the fast path ([`skills/grilling/SEAM.md`](../../skills/grilling/SEAM.md)). An open seam does
   not fail the four checks of the fast path.
2. The agent states each behaviour of the change as a requirement with WHEN/THEN scenarios, in
   the delta specs ([The change folder](#the-change-folder)).
3. The agent gives each slice its `Seam`, the public interface where its tests go, agreed in
   explore or propose, and its `Done when` line, which needs a test too unless it only restates
   that the delivered scenarios pass ([The Slices section](#the-slices-section)).
4. If a slice only adds tests for behaviour that exists: its `Delivers:` line starts with
   `Tests only:`, a *tests-only slice*, so that the build runs a break check in place of the red
   check.
5. Later, in the build, a fresh test writer loads `tdd`
   ([`skills/tdd/SKILL.md`](../../skills/tdd/SKILL.md)) and writes tests at the slice's Seam for
   every delivered scenario and Done when line, taking expected values from the spec only
   ([Stage 3: Tests first of build](build.md#stage-3-tests-first)).

> [!IMPORTANT]
> **Stops for the owner when** a seam is still open (propose asks one question per distinct seam
> before writing, including on the fast path).

> [!NOTE]
> **Open:** The flow has no test strategy yet. Explore and propose settle where the tests go (the
> seam) and what they show (the scenarios and the Done when line); how to test sits in the `tdd`
> skill, which the test writer loads in the build. Until a test strategy is decided, the flow
> works with these steps.

## Stage 3: Change design

| | |
| --- | --- |
| Runs | Always |
| Goes in | The decisions, the claims and the seams. |
| Who acts | The agent. |
| Checks | No script check. |
| Comes out | The change folder: proposal, delta specs, design with its Slices section, and tasks. |
| Stops for the owner | None |

1. The agent searches every spec for affected behaviour or workflow rules, also in specs that the
   decisions do not name, so that every broken requirement gets a delta.
2. The agent writes the change folder following the repo's artifact rules
   ([OpenSpec](setup.md#openspec)): the proposal, the delta specs, `design.md` and `tasks.md`
   ([The change folder](#the-change-folder)).
3. The agent ends `design.md` with the `## Slices` section ([The Slices section](#the-slices-section)).
4. The agent writes one task section per slice ([The task sections](#the-task-sections)).

### The change folder

The *change folder* sits at `openspec/changes/<name>/` and holds:

- `proposal.md`: why the change exists and what it changes.
- Delta specs (`specs/<capability>/spec.md`): ADDED, MODIFIED or REMOVED requirements using SHALL
  or MUST with WHEN/THEN scenarios; archive folds them into the repo's *main specs* (delivered
  behaviour only).
- `design.md`: the design, including `## Slices` ([The Slices section](#the-slices-section)).
- `tasks.md`: one task section per slice ([The task sections](#the-task-sections)).
- `evidence/<nn>-<name>/`: present only when a side step ran
  ([The side step](explore.md#the-side-step)).
- `questions.yaml`: the question ledger ([The ledger](README.md#the-ledger)).

OpenSpec's `openspec-new-change`, `openspec-continue-change` and `openspec-update-change` skills
build or revise planning files part by part.

> [!NOTE]
> **Optional:** User stories. `proposal.md` holds a `## User stories` list (at most about seven
> lines by default, `As a <actor>, I want <feature>, so that <benefit>`). Changes with no
> user-visible behaviour write none. Verify then runs the *user-story check* to ensure a
> requirement covers each story.

> [!NOTE]
> **Optional:** With an enhancement store ([An enhancement
> store](optional-parts.md#an-enhancement-store)), a change that delivers a line of a live entry
> names the entry and the line in its proposal.

> [!NOTE]
> **Open:** One split is tentative: OpenSpec's generated skills keep writing the change files, and
> the kit skills ([The kit](setup.md#the-kit)) give them input and check them. Until it is
> settled, a project works with that split.

### The Slices section

The `## Slices` section of `design.md` holds one *slice block* per slice, headed
`### S<n>: <name>`, with four fields:

- `Delivers`: what the slice delivers, such as the scenarios it makes true.
- `Seam`: the public interface where the slice's tests go, agreed in explore or propose.
- `Depends on`: the slices it needs first, or "none".
- `Done when`: when the slice is done. This *Done when line* needs a test too unless it only
  restates that the delivered scenarios pass.

Every slice is a real slice. None is a try-out: that is the side step's job.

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

## Stage 4: Open points and records

| | |
| --- | --- |
| Runs | Always |
| Goes in | The change folder, the question ledger, the evidence folders and the captures of the run folder. |
| Who acts | The agent; the owner answers an open owner decision. |
| Checks | No script check. |
| Comes out | The ledger and the kept evidence folders in the change folder; each capture written into its repo file. |
| Stops for the owner | An owner decision is open. |

1. If an owner decision is open: propose asks it as one question. On the fast path this fails the
   second check instead.
2. If an assumption is open: propose settles it in a side step and goes on
   ([The side step](explore.md#the-side-step)).
3. The agent moves the question ledger and the kept evidence folders into the change folder, and
   records any new choices in the ledger. On the fast path, it starts the ledger there.
4. The agent writes each capture of the run into its repo file
   ([Glossary and decision records](explore.md#glossary-and-decision-records)).

> [!IMPORTANT]
> **Stops for the owner when** an owner decision is open (propose asks it as one question; on the
> fast path this fails the second check instead).

## Stage 5: Checks and gate

| | |
| --- | --- |
| Runs | Always |
| Goes in | The written change folder. |
| Who acts | The agent; the owner at the plan gate when its criteria hold. |
| Checks | OpenSpec's validate before the plan gate; the *slice check* script where it is configured; the ledger lint, which finds ledger ids in the change files. |
| Comes out | A change folder that passes its checks, ready for the build. |
| Stops for the owner | Optional: at the plan gate, when its criteria hold. |

1. The agent runs OpenSpec's validate.
2. Optional: The agent runs the configured slice check script (the check scripts callout of
   [Stage 3: Tests first of build](build.md#stage-3-tests-first)).
3. The agent runs the ledger lint on the change folder. It lists each ledger id that stands in a
   change file, and the agent corrects each hit.
   Change files name no option letter, step number or decision number either, and each decision in
   `design.md` stands under a `###` title with a plain explanation of what it is, why, and what was not
   chosen.
4. Optional: With owner gates ([Owner gates](optional-parts.md#owner-gates)), propose ends
   with the plan gate, which may stop for the owner.
5. The agent reports the change folder and leaves it uncommitted: the build's first commit
   carries it. It appends `ended` to `run.yaml` and names the next phase, build.

> [!NOTE]
> The slice check has no by-hand form, and OpenSpec's validate never reads `design.md` (OpenSpec
> 1.17.0 and 2.1.0). Without check scripts, no Slices form check runs in this phase.
