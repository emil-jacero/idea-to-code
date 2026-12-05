# Build phase: three UI variants (PROTOTYPE, throwaway)

## Question
What should one phase screen of the new workflow.html walkthrough look like, for a reader deciding whether to try the kit? The Build phase is the test case.

## Setup
A standalone HTML file, `prototype.html`, with no change to the repo checkout. The page is a single static file with no dev server, so no worktree was needed (a deviation from the UI branch's worktree step). Content is from docs/reference/build.md at 2923a21.

## Run
Open `prototype.html` in a browser. Switch with `?variant=A|B|C`, the bottom bar, or the arrow keys.

- A, Story column: claim, in and out, the example's commit log as hero, four folded steps, one owner box, one "What if" link.
- B, Step-through with live repo: seven steps on the left; a panel on the right shows files, commits and terminal output for each step.
- C, Diagram first: the slice loop as a clickable diagram; one card under it; a toggle adds the failure branches.

Screenshots were taken and shown to the owner, then removed: the leak check of `maintainer/check_tree.py` reads binary files and finds a home-folder pattern in PNG bytes. Re-render with any browser from `prototype.html`.

## Outcome
Owner picked A plus the live panel of B, with C behind a details button per phase. Hypothesis held: the story column reads calmest; the panel shows the guarantee.
