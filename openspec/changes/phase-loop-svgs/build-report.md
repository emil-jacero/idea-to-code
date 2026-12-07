# Build report: phase-loop-svgs

Base: main

## Slices

### S1: The stage maps of Explore, Propose and Build

- `b110fcf` test(diagrams): cover the stage maps of explore, propose and build (also carries the change folder)
- `61e27cd` docs(workflow-docs): add the stage maps of explore, propose and build

### S2: The stage maps of Verify and Pull request and archive

- `7f9650e` test(diagrams): cover the stage maps of verify and the pull request
- `c63adc1` docs(workflow-docs): add the stage maps of verify and pull request

## Before the first slice

The test command passed (7 tests skipped: the site-build tests, because markdown-it-py is not installed outside CI). The check command passed. The plan gate was already approved.

## Assumptions

- How does the test find the image line? It is the one line between the last stage-list item and `## Stage 1`.
- How is the token scenario tested? The light and dark tokens are compared with those of `diagrams/per-slice.svg`. Literal colours stay with `maintainer/test_diagrams.py`.
- Where does the list of dashed stages come from? From the `Runs` rows of the documents, checked against the list of the spec.
- Where does each map put its loop?
  - Explore: a loop on Decisions, "next question"; Side work goes back to Decisions.
  - Propose: a loop on Checks and gate, "correct, check again".
  - Build: Code back to Tests first, "next slice" (`build.md`, Stage 4).
  - Verify: Fix round back to Repo checks, "verify again" (`verify.md`, Stage 5, "runs verify once more").
  - Pull request and archive: Merge back to Pull request, "open finding" (Stage 3 stops for an open review finding).
- How long is the alt text? Two to five words, in the form `<Phase> stages`.
- Move a clipped label or widen the maps? All five maps share a `viewBox` 560 wide.
- Does the seam sentence in `explore.md` keep its meaning? "The owner agrees every seam before the change is written" says the same as the old wording.

## Bugs fixed, fix slices and leads

- S1: the label "correct, check again" on the Propose map was clipped at the edge of the `viewBox`. A render showed it. A fresh code writer widened all the maps before the code commit.
- No bug left, no fix slice, no lead.

## Disputed tests and guard tests

None.

## The prose trims of S2

The owner's answer at the stop before S2 asked for a trim of about 20 to 30 words. The reference documents went from 19,172 words (with the five image lines) to 19,148, under the limit of 19,166:

- `explore.md`, `propose.md`, `build.md`, `verify.md`: "The stages of this phase follow" became "The stages follow".
- `explore.md`: "Every seam is agreed with the owner before the change is written" became "The owner agrees every seam before the change is written".
- `verify.md` intro: "the owner starts verify in a fresh session, never in the build session (a worker session aside)" lost its last part. Stage 1 of `verify.md` still states it.
- `pull-request-and-archive.md` intro: "not in time order, because when the archive runs is open" became "not in time order: when the archive runs is open".

## Base failures, checkout failures and failed checks

None. The test lock held at each slice.

## Stops

1. Before S2, at the gate. The nine reference documents held 19,165 words after S1, and the `workflow-docs` spec and `check_tree.py` check f require fewer than 19,166. Two more image lines would break the check. The owner chose to trim about 20 to 30 words of redundant prose, with no change of meaning, over not counting image lines or one-word alt texts. The answer changes no spec, design or task.
2. The resume after that stop, at S2 (a).
3. During S2, the build agent handed back while a second code writer was still at work. The session checked that writer's trims, ran the test lock and the test command, and made the code commit.

Project rules: i2c.yaml rules (no rules.commit, so the defaults; parts.commit_type_releases is off), AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, exit 0 at both code commits.
