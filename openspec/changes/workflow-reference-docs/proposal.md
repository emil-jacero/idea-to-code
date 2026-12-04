# Proposal

## Why

`WORKFLOW.md` is one file of 13,569 words. It tells the flow as five large steps, and inside a step it mixes parts in time order, exception branches and file descriptions, so a reader cannot see which smaller piece of a step a rule belongs to. The owner wants a reference with three levels (phase, stage, step), one document per phase, and each phase document tells its stages.

## What Changes

- **BREAKING** `WORKFLOW.md` is removed. A new folder `docs/reference/` holds the whole reference in nine Markdown documents: `README.md` (the overview and the rules of every phase), `explore.md`, `propose.md`, `build.md`, `verify.md`, `pull-request-and-archive.md`, `other-roads.md`, `optional-parts.md` and `setup.md`. A link into `WORKFLOW.md` from outside this repo breaks.
- The reference uses three levels. A phase is one of the five large parts of the flow. A stage is a smaller part of a phase with one focus. A step is one action. The word "step command" keeps its name, and so does "side step".
- Each phase document has one section per stage, 26 stages in all. Each stage section has one fixed frame (when it runs, what goes in, who acts, the checks, what comes out, where it stops for the owner) and its steps as a numbered list. A stage that runs only on a condition, or only when a repo turns it on, says so in its frame.
- The stage "Test design" of Explore and of Propose tells what the flow does today, with one Open note: the flow has no test strategy.
- Exact commands, trailer syntax and JSON fields stay in the skills. The documents link to the skill file that owns them.
- `maintainer/check_tree.py` gets the rules of the documents: the form of a phase document, the fixed phrases in the document that holds them, the links, and no mention of `WORKFLOW.md` outside `openspec/`.
- `maintainer/check_page.py` reads `docs/reference/` in place of `WORKFLOW.md`. A pointer of `workflow.html` names a document and a heading.
- `workflow.html` keeps its layout. Its pointers move to the new documents, and its words follow them (phase, where the five are meant).
- `README.md`, `profiles/TEMPLATE.md`, `examples/` and `maintainer/` point at the new documents.

This change adds no HTML file. A second page that shows the three levels is a change of its own, after this one.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `workflow-docs`: the reference moves from `WORKFLOW.md` to nine documents under `docs/reference/`, the phase documents get the form of stages, and both check scripts read the new documents.
- `harness-support`: the requirement on setup docs names `README.md` and `docs/reference/setup.md`.

## Impact

- Files removed: `WORKFLOW.md`, `maintainer/test_workflow_md.py` (its tests are replaced by tests on the new documents).
- Files added: the nine documents under `docs/reference/`, and tests under `maintainer/`.
- Files changed: `maintainer/check_tree.py`, `maintainer/check_page.py`, `maintainer/README.md`, the tests under `maintainer/`, `workflow.html`, `README.md`, `profiles/TEMPLATE.md` (68 links), `examples/openspec-config.yaml`, `examples/questions.yaml`, `maintainer/designs/question-ledger.md`, `docs/research/scientific-method-in-software-engineering.md` (two dashes).
- No skill file changes. The skills call a phase a "step" in some places, and they keep that word.
- A project whose own profile was made from `profiles/TEMPLATE.md` links into `WORKFLOW.md`. Those links break, and the project points them at the new documents.
- No new dependency.
