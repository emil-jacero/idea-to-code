# Proposal

## Why

`workflow.html` copies the whole reference into one page of about 10,000 pixels, with nine kinds of marks to learn and every edit of `docs/reference/` made twice by hand. A reader who decides whether to try the kit gets the detail of the flow before its promise. The reference documents now hold every rule, so the page can teach instead of mirror.

## What Changes

- **BREAKING** `workflow.html` becomes a walkthrough of one change, for a reader who decides whether to try the kit. It has a first screen, one screen per phase and a closing screen. It no longer mirrors `docs/reference/`: it may leave out and simplify, and it must not contradict the reference.
- Each phase screen tells the phase in the running example (refuse an upload with an empty file name): what the phase promises, what goes in and comes out, a live repo panel that the reader steps through, what the owner does, a "What if" disclosure, and the loop diagram of the phase behind a button. The repo in the panel grows from phase to phase.
- The views Who and how, Roads, Parts and Set up leave the page. The closing screen links to the install steps of `README.md` and into `docs/reference/`.
- **BREAKING** `maintainer/check_page.py` drops the checks that tie the page to the reference: a pointer for each reference document, the `data-src` pointers, the inline copies of the figures and their captions. The word limit falls from 4,900 to 2,500. New checks hold the form of the walkthrough.
- The page drops the ids of the old `WORKFLOW.md` anchors and the tabs. Old links into the page land at its top.
- `README.md`, `maintainer/README.md` and `maintainer/designs/workflow-md-anchors.md` drop the rule that a change of the reference is made by hand in the page, and state the new rule.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `workflow-docs`: the form of `workflow.html` and the checks of `maintainer/check_page.py` change; the requirements on the Flow spine, the If cards, the page pointers and the figure parity go.

## Impact

- `workflow.html`, rewritten.
- `maintainer/check_page.py`, `maintainer/test_check_page.py`, `maintainer/README.md`, `maintainer/designs/workflow-md-anchors.md`, `README.md`.
- `diagrams/` and `docs/reference/` do not change. The page draws its own loop diagrams.
- The open change `project-config-and-setup` lists `workflow.html` among the files that follow it. After this change, its tasks change the page only where the walkthrough names what changed.
