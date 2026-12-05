# The page by hand: the panel steps on, and the page without its script

## Question

Does `workflow.html` step through the live repo panel with its script, and does it read as one
scroll without it? These are the two scenarios of the spec that no test checks: The panel steps
on, by hand, and The page reads without its script, by hand.

## Setup

Google Chrome, headless, at a window of 1,440 by 1,000 pixels, on `workflow.html` of this change's
branch. A small script drove the browser over the DevTools protocol: it clicked the panel's own
buttons, pressed the arrow keys, and read which screens and steps show. For the second check, the
same protocol turned JavaScript off before the page loaded.

## Check 1: The panel steps on, by hand

Opened `workflow.html#build`, then clicked Next in the panel of `build` four times, Back once and
Next once. What the page showed after each action:

| Action | Hash | Screen shown | Steps shown | Counter |
| --- | --- | --- | --- | --- |
| open `#build` | `#build` | build | build-1 | step 1 of 9 |
| Next | `#build-2` | build | build-1, build-2 | step 2 of 9 |
| Next | `#build-3` | build | build-1 to build-3 | step 3 of 9 |
| Next | `#build-4` | build | build-1 to build-4 | step 4 of 9 |
| Next | `#build-5` | build | build-1 to build-5 | step 5 of 9 |
| Back | `#build-4` | build | build-1 to build-4 | step 4 of 9 |
| Next | `#build-5` | build | build-1 to build-5 | step 5 of 9 |
| right arrow key | `#verify` | verify | | |
| left arrow key | `#build` | build | build-1 to build-5 (kept) | step 5 of 9 |
| reload at `#build-3` | `#build-3` | build | build-1 to build-3 | step 3 of 9 |

Screenshot `build.png` (`#build` at load): only the Build screen shows. The rail marks Build. The
story column holds the kicker "Phase 3 of 5", the heading, the promise, the boxes Goes in and
Comes out, the owner note in plum, and the closed What if and How it loops. The panel shows step 1
only: the line "from propose: the change folder, uncommitted", the build command, `Base: main` and
"baseline: 12 passed". Its Back button is greyed, and the counter reads "step 1 of 9".

Screenshot `build-next.png` (after the clicks, at step 5): the panel shows steps 1 to 5. Steps 1
to 4 stay shown with a muted caption, and step 5, "(d) Tests commit", is marked with a filled
number and a tinted row. It shows the tests commit `test(upload): cover the empty file name
refusal` with `Tests-For: S1`. The line from propose, the state that the phase before left, stays
shown at the top of the panel.

A defect showed in the first take of `build-next.png`: as the panel grew, the space between the
Goes in boxes and the owner note grew with it. The grid of the phase screen now gives the extra
height to the lower row of the story column. The second take shows the story column with no gap.

Also opened with all `<details>` open, on `#explore`, `#build` and `#verify`: each loop diagram
draws its marks. The Build diagram is wide (seven parts and the loop back), so its labels are small
at this width but readable.

## Check 2: The page reads without its script, by hand

Opened `workflow.html` with JavaScript off. The page measured 6,283 pixels in height.

- All seven screens show, in order: start, explore, propose, build, verify,
  pull-request-and-archive and try-it.
- All 29 steps of the five panels show (29 of 29), each with its caption and its state lines.
- No panel Back or Next button shows (0 of 5): they stay hidden without the script.
- The `js` class is not set on the page, so no rule of the script's view applies.

Screenshot `no-script.png` (full page): one scroll, each screen under the one before, cut by a
line. Each phase screen shows its story column and, beside it, its whole panel. The What if and
How it loops disclosures are closed and open by a click, since `<details>` needs no script. The
screen links Back and Next still work as in-page links.

## Outcome

Both scenarios hold. The panel steps on with its own Back and Next, the steps before stay shown,
and the hash follows the step. Without the script, the page is one scroll of every screen and
every step.

The three screenshots are not in the repo: the leak check of `maintainer/check_tree.py` reads
binary files and finds local-path patterns (a home-folder prefix, a drive letter) in the PNG
bytes, 36 hits in the three files. By the owner's answer, they stay in the run folder of this
change, `.i2c/runs/workflow-guide-redesign/evidence/02-page-by-hand/` in the primary checkout,
which git ignores. Re-render them with any browser from `workflow.html`.
