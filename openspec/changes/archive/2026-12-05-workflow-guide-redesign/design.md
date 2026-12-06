# Design

## Context

`workflow.html` holds the whole flow in five tabs. At rest its Flow view is about 10,000 pixels tall at a width of 1,440, with 33 `<details>` blocks and 40 popovers. It has 4,785 of 4,900 words. `maintainer/check_page.py` ties it to `docs/reference/`: a `data-src` pointer for each reference document, an inline copy of each figure that the documents link, and each caption word for word. Its script has 106 of 120 lines.

Five test files read the page: `test_check_page.py`, `test_workflow_html.py`, `test_diagrams.py`, `test_phase_wording.py` and `test_readme.py`.

The decisions of the owner stand in `questions.yaml` of this change folder. This document states what follows from them.

## Goals / Non-Goals

**Goals:**

- A reader who decides whether to try the kit sees the promise of each phase first, and the detail only on a click.
- The page changes only when the walkthrough is wrong, not when a rule of the reference changes.
- A script checks the form of the walkthrough, so a later edit cannot drop a phase, a panel or a loop diagram.

**Non-Goals:**

- No change to `docs/reference/` or to `diagrams/`.
- No browser test. The step-through and the page without script are checked by hand, with a screenshot (the owner's answer to the seam).
- No content for adopters beyond the closing screen: setup, optional parts and other roads stay in the reference.

## Decisions

### The prototype

`evidence/01-build-phase-ui/prototype.html` holds three variants of the Build screen. The owner took the story column of variant A, the live repo panel of variant B, and the loop diagram of variant C behind a button. The README of that folder records the pick. The build writes the page from the specs, not from the prototype code.

### The screens

```text
start                     one sentence, the five phases, "Walk through a change"
explore ... pull-request-and-archive
  kicker                  "Phase 3 of 5"
  heading + promise       one line each: "Build: tests first, then code"
  goes in -> comes out    two short boxes
  live repo panel         steps of the phase; files, commits and output per step
  owner note              "What you do: ..."
  What if                 <details>: the stops and branches of the phase, one line each
  How it loops            <details>: the loop diagram of the phase, inline SVG
  Back / Next
try-it                    install link to README.md#set-up, links into docs/reference/
```

The first screen says "five phases", so `test_phase_wording.py` keeps passing.

### The markup contract

The checker finds the parts by data attributes, not by class names, so that the CSS can change freely.

| Part | Markup |
|---|---|
| Screen | `<section data-screen id="<id>">`, ids in the order of the spec |
| Panel | `<ol data-panel>` inside a phase screen |
| Step | `<li data-step id="<phase>-<n>">`, `n` from 1 without a gap, with text |
| Owner note | one element with `data-owner` in each phase screen |
| What if | `<details data-what-if>` with a `<summary>` |
| Loop diagram | `<details data-loop>` with a `<summary>` and one `<svg>` |

Alternative: class names. Rejected, because a rename of a style would break the check.

### The live repo panel

Each step holds its text in the HTML: a caption of one line, then the state lines (a file, a commit, a line of output). The repo grows across the phases: the first step of a phase repeats the end state of the phase before it in one line ("5 commits on refuse-empty-file-name"). So a reader who opens `#verify` directly still sees what Build left.

Alternative: the step data in a JavaScript array. Rejected: the script would pass 120 lines, and the page would not read without it.

The content of the panels, by phase:

- Explore: the idea, the claims checked, the questions and answers in `questions.yaml`.
- Propose: `proposal.md`, `spec.md` with its scenario, `design.md` with two slices, `tasks.md`.
- Build: the seven parts of a slice, as in the prototype, then the five commits: the tests commit and the code commit of each of the two slices, and the commit of `build-report.md` alone.
- Verify: the test and check commands, the code review, the comparison, the verdict.
- Pull request and archive: the archive commit, the pull request, the squash merge on main.

### The script

One inline script, under 120 lines, with no network and no storage call:

- It shows one screen at a time. The hash names the screen (`#build`) or a step (`#build-3`).
- Back and Next, the left and right arrow keys, and the links of the first screen move between screens. The keys are not caught in a form field.
- In a panel, its own Back and Next show the steps one at a time; the steps before the current one stay shown.
- Without the script every screen and every step is shown, in one scroll.

### The loop diagrams

The page draws one small SVG per phase, by hand, with the colour tokens of the page. They are not copies of `diagrams/`, and no check compares them. The marks follow the figures of the reference: a dot for a start, a diamond for a check, a box for an agent that writes, a ring for an end.

### The checker

`maintainer/check_page.py` changes like this:

- Removed: check 2 (a pointer for each document), check 4 (`data-src`), check 10 (inline figures) and check 10b (captions). The reading of `docs/reference/` for the pointers and the figures goes with them.
- Changed: the word limit is 2,500 outside SVG.
- Kept: ids once, in-page links, `<details>` with `<summary>`, popovers, colour tokens, dashes, private words, version numbers, the page frame and the script rules.
- Added: the screens in order, the closing links, the panel and its steps, the owner note, the What if and the loop diagram of each phase, and each relative link of the page names a file of the tree.

The `data-src` attribute is not refused: it is no longer read.

### The tests that follow

- `test_check_page.py`: the tests of pointers, figure parity and captions go; new tests cover each scenario of the checker on sample pages; the real-page test checks the walkthrough.
- `test_workflow_html.py`: its tests of the Flow spine, the If cards, the Expand all control and the synced figures go. It keeps a guard that the real page passes `check_page.py`.
- `test_diagrams.py`: the guard that the page holds synced figures goes; the height tests stay.
- `test_check_page.py`, test of the old ids: goes. The page drops the 58 ids of the old `WORKFLOW.md` anchors. `maintainer/designs/workflow-md-anchors.md` keeps its map for links from a profile, and drops the sentence that the page keeps the ids.

### The docs that follow

- `README.md`: the line of `workflow.html` in the reading table says "a walkthrough of one change"; the part on editing the page drops the hand-sync rule and the five page rules, and says the page may simplify but must not contradict the reference.
- `maintainer/README.md`: the paragraph on `check_page.py` names the new checks and the limit of 2,500.

## Risks / Trade-offs

- [The panels of five phases take most of the 2,500 words] → Each step has one caption line; the state lines are short code, which counts few words. The Build screen of the prototype holds about 400 words.
- [An old link into the page, such as `workflow.html#per-slice`, lands at the first screen] → Accepted: the page is not a reference. The anchor map still moves a profile's link into `docs/reference/`.
- [The page drifts from the reference and states a rule that is no longer true] → The rule "must not contradict" is checked by review only. The walkthrough states promises, not mechanics, so it has few rules that can drift.
- [The open change `project-config-and-setup` lists `workflow.html` among its files] → After this change, that change edits the page only where a screen names what it changes. Its tasks say "the flow document" for the reference, so they do not depend on the old page.
- [The main branch fails 17 tests today] → The tree check reads git-ignored files under `.i2c/`, and a scratch file of another run names `WORKFLOW.md`. That is a base failure: the build's baseline run shows it, and the owner decides it once.

## Assumptions

These choices of the agent stand for the plan gate. No answer of the owner settles them.

- The step data stands in the HTML, not in the script.
- The checker keeps the guardrails above and drops the parity checks.
- The word limit is 2,500.
- The views Who and how, Roads, Parts and Set up become the closing screen.
- The first screen holds one sentence, the five phases and one button.
- Each screen and each step has a hash, and each panel starts from the end state of the phase before.
- The page drops the ids of the old `WORKFLOW.md` anchors.
- The checker finds the parts by data attributes.
- The checker adds a check that each relative link of the page names a file of the tree.
- The screenshots of the prototype are not kept, because the leak check of the tree reads PNG bytes.

## Slices

### S1: The checker and the walkthrough page
Delivers: scenarios A page without a phase screen fails check_page.py, Phase screens out of order fail check_page.py, A closing screen without the install link fails check_page.py, A phase screen without a panel fails check_page.py, A step id out of form fails check_page.py, An empty step fails check_page.py, A phase screen without its loop diagram fails check_page.py, A phase screen without the owner note fails check_page.py, A page without pointers and figure copies passes check_page.py, A relative link to a missing file fails check_page.py, A page over 2,500 words fails check_page.py, Valid interactive page passes check_page.py, Details element without summary fails check_page.py, Broken popovertarget fails check_page.py, The real page passes as a walkthrough, The panel steps on, by hand, The page reads without its script, by hand, The branch SVGs stay short (guard)
Seam: the command line of `maintainer/check_page.py`, run on sample pages and on the real page by `maintainer/test_check_page.py`; the two scenarios by hand, with a screenshot each
Depends on: none
Done when: the tests of `test_check_page.py` pass, the tests of pointers, figure parity, captions and old ids are gone from it, `check_page.py` reads no file of `docs/reference/`, `python3 -I maintainer/check_page.py` passes on `workflow.html`, `test_workflow_html.py` and `test_diagrams.py` hold no test of the old page, and `evidence/` of this change holds a note of the two checks by hand

The checker and the page are one slice: the new checker refuses the old page, so four tests that run it on the real page stay red until the page is rewritten.

### S2: The docs follow the page
Delivers: the rule of The page may simplify the reference, in `README.md`, `maintainer/README.md` and `maintainer/designs/workflow-md-anchors.md`
Seam: the real-repo tests of `maintainer/test_check_page.py` that read `maintainer/README.md`
Depends on: S1
Done when: `maintainer/README.md` names the limit of 2,500 and no `data-src` pointer, `README.md` holds no hand-sync rule for the page, and `python3 -I -B maintainer/check_tree.py` shows no failure of its own
