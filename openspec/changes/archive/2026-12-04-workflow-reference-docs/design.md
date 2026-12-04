# Design

## Context

See `proposal.md` for the reason. The state of main that the design rests on:

- `WORKFLOW.md` holds 13,569 words in five chapters: 1 Start here, 2 The path (Step 1 to Step 5 and After main), 3 Other roads, 4 Optional parts, 5 Setting up a project. It has 58 heading anchors and 7 figures.
- `maintainer/check_tree.py` reads the whole tree outside `.git`, `maintainer/` and `.agents/skills/`. It requires six fixed phrases in `WORKFLOW.md`, three link targets from it, and it checks the relative links of `WORKFLOW.md`, `README.md` and `profiles/TEMPLATE.md`. It takes `--tree DIR` to check another copy.
- `maintainer/check_page.py` reads `workflow.html`, `WORKFLOW.md` and `diagrams/` from the folder above the script. It requires each heading anchor of `WORKFLOW.md` as an id of the page once, each `data-src` to name such an anchor, each figure of `WORKFLOW.md` inline in the page, and each caption word for word. The page has 244 pointers with 78 different values, and 4,804 of its 4,900 words.
- `profiles/TEMPLATE.md` links into `WORKFLOW.md` with 68 full addresses on this repo's main branch. The link check skips a full address today.
- The tests are `maintainer/test_*.py`, run with `python3 -m unittest` from the repo root. `maintainer/test_workflow_md.py` reads `WORKFLOW.md` itself.
- Main fails its own checks today: `docs/research/scientific-method-in-software-engineering.md` holds two en-dashes (lines 20 and 160), so the leak check of `check_tree.py` fails, and with it four guard tests.
- `openspec/config.yaml` names no test command. The build asks the owner for it before the first slice. `maintainer/README.md` names `python3 -m unittest`.

## Goals / Non-Goals

**Goals:**

- Every rule of `WORKFLOW.md` has a place in one of the nine documents. No rule is dropped, and no rule of the flow changes.
- The form of the documents is checked by `maintainer/check_tree.py`, so that a later edit cannot break it without a failed check.
- The repo's checks and tests pass after every slice.

**Non-Goals:**

- No skill file changes. The skills keep their words, also where they call a phase a step.
- No second HTML page. The page that shows the three levels is the next change, with a layout prototype first.
- No test strategy for the flow. The stage `Test design` marks the gap with an Open note.
- No change to the layout of `workflow.html`.

## Decisions

### The owner's decisions

The ledger, `questions.yaml` in this folder, holds each decision with its source. The owner decided: both built changes land first; `WORKFLOW.md` is removed; one document per phase and one per other topic, all in `docs/reference/`; three levels with the words phase, stage and step; "step command" keeps its name; the 26 stages; a fixed frame per stage, with exact mechanics by link to the skills; the stage `Test design` tells what exists and marks the gap; `workflow.html` is edited in this change and the second page is a change of its own; one test seam.

### The nine documents and their sources

| Document | Holds | Source in `WORKFLOW.md` |
| --- | --- | --- |
| `README.md` | The overview: what the flow is, the three levels, the phases and their stages, who does what, how the agent asks, the rules of every phase (the ledger, the run folder), the reading map | Chapter 1, and `The ledger` and `The run folder` of Step 1 |
| `explore.md` | Phase 1 in six stages | Step 1 |
| `propose.md` | Phase 2 in five stages | Step 2 |
| `build.md` | Phase 3 in six stages | Step 3 |
| `verify.md` | Phase 4 in six stages | Step 4 |
| `pull-request-and-archive.md` | Phase 5 in three stages, then `After main` | Step 5 and After main |
| `other-roads.md` | A small change, a bug, work outside a change | Chapter 3 |
| `optional-parts.md` | The six optional parts | Chapter 4 |
| `setup.md` | What a repo needs, the skills, the project's profile | Chapter 5 |

The ledger and the run folder go to the overview because every phase uses them. Explore tells of them at the stage that starts them, by a link. This placement is a choice of this plan (assumption).

### The form of a phase document

```text
# Phase <n>: <name>

<what the phase is for, its command, what goes in and what comes out>

<one sentence with a link to README.md#the-phases-and-their-stages>

1. [Stage 1: <name>](#stage-1-<name>)
2. ...  (the stage list: one link per stage section, in order)

## Stage <n>: <name>

| | |
| --- | --- |
| Runs | Always  (or: Only when <condition>) |
| Goes in | ... |
| Who acts | ... |
| Checks | ... |
| Comes out | ... |
| Stops for the owner | ...  (or: None) |

1. <step>
2. Optional: <step that a repo turns on>
3. If <condition>: <step that runs only then>

> [!IMPORTANT]
> <a stop for the owner, where the stage has one>

> [!NOTE]
> **Open:** <an open point, where the stage has one>

### <a detail of the stage, where it needs one>
```

- The frame is a table, because the present summary table of a step has the same job and the checker can read its rows. The row `Runs` is added to the five fields that the owner agreed, so that a conditional stage is marked in the same place in every document (assumption).
- A step that does not always run starts with `Optional:` or with `If`. A step says when it runs where the focus of a stage breaks the time order.
- A stage may hold `###` sections for a detail that the page or another document points at (for example the change folder, the fix round routes).
- The six Open notes of `WORKFLOW.md` move unchanged to the stage that holds their subject. The order of the last phase stays an open point.
- The stage table of the checker is the one place that holds the 26 names. The overview's list and the headings of the phase documents are checked against it.

### The stages and their sources

| Phase | Stage | Runs | Source |
| --- | --- | --- | --- |
| Explore | 1 Intake | Always | the explore command: the idea, the fresh-base check, the repo guide, the start of the run |
| Explore | 2 Facts | Always | the look-up of code, tests, docs and specs, the checked claims, the design question |
| Explore | 3 Decisions | Always | `The grill` |
| Explore | 4 Test design | Always | the seam questions of the grill |
| Explore | 5 Side work | Only when | the side steps: prototype, research, glossary term or decision record, bug diagnosis |
| Explore | 6 Record and hand-off | Always | `The track question` (optional), the record, the next command |
| Propose | 1 Intake | Always | the fresh-base check, the read of the ledger, the fast path checks |
| Propose | 2 Test design | Always | the open seams, one scenario per behaviour, the Seam and Done when of a slice, a slice that only adds tests |
| Propose | 3 Change design | Always | the spec search, `The change folder`, `The Slices section`, `The task sections` |
| Propose | 4 Open points and records | Always | the owner decision, the assumptions, the move of the ledger, the evidence folder, the captures |
| Propose | 5 Checks and gate | Always | the validation, the slice check script (optional), the plan gate (optional), the report |
| Build | 1 Intake | Always | the choice of the change, the read of its state, the resume |
| Build | 2 Set-up | Always | `Before the first slice` |
| Build | 3 Tests first | Always | `Per slice`, parts (a) to (d) |
| Build | 4 Code | Always | `Per slice`, parts (e) to (g) |
| Build | 5 Trouble | Only when | `When a part fails`, `A disputed test`, `A bug found during the build` |
| Build | 6 Report and hand-off | Always | `The final report` |
| Verify | 1 Intake | Always | the choice of the change, the fresh session |
| Verify | 2 Repo checks | Always | the test command, the check command, the test lock, the slice check (optional), the ADR review |
| Verify | 3 Review | Always | `The verify rules file`, the code review, the unasked work, OpenSpec's comparison |
| Verify | 4 Report and verdict | Always | the report and its verdict |
| Verify | 5 Fix round | Only when | `The fix round` |
| Verify | 6 Result gate and hand-off | Always | the result gate (optional), the next step |
| Pull request and archive | 1 Archive | Always | `The archive` |
| Pull request and archive | 2 Pull request | Always | `The pull request` |
| Pull request and archive | 3 Merge | Always | `The merge` |

### The rules of the tree checker

`check_tree.py` gets one new check for the reference documents, and three of its present checks change. The new rules, in the words of the specs:

- The set: the nine documents exist, `WORKFLOW.md` does not, and no file outside `openspec/` names it.
- The form: the stage list and the link to the overview's list before the first stage, stage headings in order, the frame rows, a numbered list, the `Runs` values, the Open note of both `Test design` stages, the overview's list of stages.
- Pure Markdown: no `<details>`, each blockquote is a GitHub alert.
- The size: fewer than 19,166 words together. This keeps the baseline of the requirement that this change removes (assumption).
- The wording: `five steps`, `five-step`, `five workflow steps` and `Step <n>:` (1 to 5) fail in `README.md`, `profiles/TEMPLATE.md`, `workflow.html`, `docs/reference/` and `diagrams/`. Other uses of the word step for a phase are found by the review of verify, not by the checker (assumption).
- The fixed phrases: the phrase on routing commands in `optional-parts.md`, the other five in `setup.md`. The three link targets are linked from a reference document.
- The links: the link check reads every document of `docs/reference/`. A full address on this repo's main branch is checked like a relative link. The address comes from the `repository` field of `.claude-plugin/plugin.json`. This rule is new: without it the 68 re-pointed links of the template are checked by nobody (assumption).

A rule comes with the slice whose documents it reads, and a form rule reads each phase document that exists. So the real repo passes after every slice. The rules on the full set come last, with the removal of `WORKFLOW.md` (assumption).

### The rules of the page checker

- `check_page.py` reads every `.md` file of `docs/reference/` in place of `WORKFLOW.md`.
- A pointer has the form `<document>#<anchor>`, for example `build#stage-3-tests-first`. An anchor alone cannot work, because four documents hold a stage `Intake`.
- The rule that each heading anchor is an id of the page once is replaced by a weaker rule: at least one pointer names each document. The page keeps its ids. A rule that each stage has a place on the page belongs to the second page, which shows the stages (assumption: this loosens a check).
- Check 10 and the caption check read the figures of all reference documents. A figure link there is `../../diagrams/<name>.svg`.

Alternative that was not taken: one generated file that joins the nine documents for the page checker. It adds a build step to a repo that has none.

### The map of old anchors

`maintainer/designs/workflow-md-anchors.md` holds one row per heading of the old `WORKFLOW.md`: the old anchor, then the document and the anchor that hold its text now. The page pointers and the 68 links of the template are moved by this map, and a project with a profile of its own uses it to move its links. The file is under `maintainer/`, so the rule on the name `WORKFLOW.md` does not read it (assumption).

### The dashes of the research document

Slice 1 replaces the two en-dashes of `docs/research/scientific-method-in-software-engineering.md` with a hyphen. The agreed seam is the command line of `check_tree.py`, and no slice can show a pass while main fails that check (assumption).

### The Purpose line of the spec

The Purpose of `openspec/specs/workflow-docs/spec.md` names `WORKFLOW.md`. A delta cannot change a Purpose, so the last slice edits that line in the spec file (assumption).

## Slices

### S1: The overview document and the base rules of the reference documents
Delivers: scenarios The overview lists the phases and their stages, An overview that leaves out a stage fails check_tree.py, A details element in a reference document fails check_tree.py, A blockquote that is no alert fails check_tree.py, A link to a missing skill file fails check_tree.py, A link to a missing heading fails check_tree.py, Reference documents at the baseline size fail check_tree.py
Seam: the command line of `maintainer/check_tree.py` and of `maintainer/check_page.py`, run by the unittest suite (`python3 -m unittest`) on the real repo and on made-up repos with planted faults
Depends on: none
Done when: `docs/reference/README.md` holds the overview with the three levels, the list of the five phases and their 26 stages, and the rules of every phase; `check_tree.py` reads `docs/reference/` for the stage list of the overview, pure Markdown, the links and the size; the two en-dashes of the research document are gone; and `python3 -m unittest`, `check_tree.py` and `check_page.py` pass

### S2: The Explore and Propose documents and the form of a phase document
Delivers: scenarios A stage out of order fails check_tree.py, A stage without a frame row fails check_tree.py, A stage without a numbered step fails check_tree.py, A conditional stage marked as always fails check_tree.py, Both Test design stages hold the Open note, A Test design stage without the Open note fails check_tree.py
Seam: the command line of `maintainer/check_tree.py` and of `maintainer/check_page.py`, run by the unittest suite (`python3 -m unittest`) on the real repo and on made-up repos with planted faults
Depends on: S1
Done when: `docs/reference/explore.md` and `docs/reference/propose.md` hold their stages in the form of a phase document, with every rule of Step 1 and Step 2; `check_tree.py` checks the form of each phase document that exists; and `python3 -m unittest`, `check_tree.py` and `check_page.py` pass

### S3: The Build and Verify documents
Delivers: the documents `build.md` and `verify.md`, which are the `build.md` and `verify.md` lines of scenario Each phase document holds its stages in order
Seam: the command line of `maintainer/check_tree.py` and of `maintainer/check_page.py`, run by the unittest suite (`python3 -m unittest`) on the real repo and on made-up repos with planted faults
Depends on: S2
Done when: `docs/reference/build.md` and `docs/reference/verify.md` hold their stages in the form of a phase document, with every rule of Step 3 and Step 4 and their three figures; and `python3 -m unittest`, `check_tree.py` and `check_page.py` pass

### S4: The last phase document and the three topic documents
Delivers: scenarios Each phase document holds its stages in order, The conditional stages name their condition, The reference documents link to the owning skill files
Seam: the command line of `maintainer/check_tree.py` and of `maintainer/check_page.py`, run by the unittest suite (`python3 -m unittest`) on the real repo and on made-up repos with planted faults
Depends on: S3
Done when: `docs/reference/pull-request-and-archive.md`, `other-roads.md`, `optional-parts.md` and `setup.md` hold every rule of Step 5, After main and chapters 3 to 5; the nine documents exist and hold all seven figures and all six Open notes of `WORKFLOW.md`; and `python3 -m unittest`, `check_tree.py` and `check_page.py` pass

### S5: The page, the diagrams and the wording follow the reference documents
Delivers: scenarios The real page passes with pointers into the reference documents, A pointer to a missing heading fails check_page.py, A pointer to a missing document fails check_page.py, A pointer without a document fails check_page.py, A reference document that no pointer names fails check_page.py, Standalone README overview SVG does not fail Check 10, Out-of-sync inline SVG fails Check 10, A figure of a reference document that the page lacks fails Check 10, A caption that differs from the reference document fails check_page.py, The repo names the five parts as phases, A document that calls a phase a step fails check_tree.py, A page that tells of five steps fails check_tree.py, Overview SVG has compact horizontal geometry and valid tokens, Simplified branch SVGs are shorter and synced with workflow.html
Seam: the command line of `maintainer/check_tree.py` and of `maintainer/check_page.py`, run by the unittest suite (`python3 -m unittest`) on the real repo and on made-up repos with planted faults
Depends on: S4
Done when: `check_page.py` reads `docs/reference/` and no longer reads `WORKFLOW.md`; every pointer of `workflow.html` has the form `<document>#<anchor>`; the page, the diagrams, `README.md` and the link texts of `profiles/TEMPLATE.md` call the five parts phases; the page keeps its layout, its ids and its 4,900-word limit; `maintainer/designs/workflow-md-anchors.md` holds the map of the old anchors; and `python3 -m unittest`, `check_tree.py` and `check_page.py` pass

### S6: WORKFLOW.md is removed and every pointer moves
Delivers: scenarios The repo holds the nine documents and no WORKFLOW.md, A missing reference document fails check_tree.py, A WORKFLOW.md at the root fails check_tree.py, A file that names WORKFLOW.md fails check_tree.py, A change folder may name WORKFLOW.md, A reference document without its fixed phrase fails check_tree.py, No link to the profile template fails check_tree.py, The template links into the reference documents, A template link to a missing heading fails check_tree.py, New reader sees the overview before setup in README.md, A person on agy follows the README
Seam: the command line of `maintainer/check_tree.py` and of `maintainer/check_page.py`, run by the unittest suite (`python3 -m unittest`) on the real repo and on made-up repos with planted faults
Depends on: S5
Done when: `WORKFLOW.md` and `maintainer/test_workflow_md.py` are gone; `check_tree.py` holds the rules on the full set, the fixed phrases, the link targets and the links into the main branch; `README.md`, `profiles/TEMPLATE.md`, `examples/` and `maintainer/` point at the reference documents; no file outside `openspec/` names `WORKFLOW.md`; and `python3 -m unittest`, `check_tree.py` and `check_page.py` pass

## Risks / Trade-offs

- [A rule is lost or changed while 13,569 words move into a new form] → Each task names the source section of each stage. The map of old anchors has one row per old heading, so a heading with no new place shows. The review of verify compares the documents with `WORKFLOW.md` of the base commit. No check can prove that no sentence was lost.
- [The frames add words] → 26 frames add about 1,500 words. The baseline of 19,166 words leaves room, and the frames replace the five summary tables.
- [The checker cannot find every use of the word step for a phase] → It finds the fixed forms. The rest is for the review of verify.
- [The page loses the rule that each heading has a place on it] → The page is checked per document only. The second page takes the stage-level rule.
- [Links from outside break] → The removal is marked BREAKING. The map of old anchors is the aid for a project that moves its links.
- [The tests of the last change read `WORKFLOW.md`] → The test writer of S5 and S6 replaces them: the fixtures of `test_check_page.py`, the link test of `test_readme.py`, and the whole of `test_workflow_md.py`.
- [The installed plugin and main differ] → This plan was written by the installed propose command, which keeps the ledger in the change folder. The skills of main also keep a run folder outside the repo's tracked files. The build starts that run folder itself.

## Migration Plan

One pull request carries the six slices. A project with a profile of its own moves its links with `maintainer/designs/workflow-md-anchors.md` after the merge. To go back, revert the pull request: no data and no skill depends on the documents.

## Open Questions

- The order of the stages Archive and Pull request stays an open point of the flow, as before this change. The document keeps the Open note.
