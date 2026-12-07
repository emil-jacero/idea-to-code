# Design

## Context

The five phase documents under `docs/reference/` each open with a numbered list of their stages, then one section per stage. Each stage section has a frame table whose `Runs` row starts with `Always` or `Only when`. Three stages run only when needed: `Side work` of Explore, `Trouble` of Build and `Fix round` of Verify. Explore, Build and Verify have six stages, Propose has five, and Pull request and archive has three.

`diagrams/` holds the SVGs of the documents. Each carries its own light and dark colour tokens in a `<style>` block, so it renders on GitHub and on the site alike. `build.md` and `verify.md` already show `per-slice.svg`, `disputed-test.svg` and `fix-round.svg` as Markdown images. The site build copies every SVG of `diagrams/`, and keeps a relative link to one relative. `maintainer/test_diagrams.py` already checks every SVG of `diagrams/` for valid XML and token-only colours.

The walkthrough, `workflow.html`, holds one inline loop diagram per phase screen. A spec requires them there, and says the walkthrough is not kept in step with the reference by hand.

## Goals / Non-Goals

**Goals:**

- One stage map per phase document, under its stage list.
- The map shows every stage, marks the conditional ones, and draws the loops of the phase.
- Tests that read the real documents and maps, so a new stage or a renamed one fails a test until its map follows.

**Non-Goals:**

- No change to the walkthrough or to its loop diagrams.
- No change to the site build.
- No change to `maintainer/check_tree.py`.

## Decisions

### The map shows stages, not steps

Each box is one stage of the document, labelled with the stage name. The steps inside a stage stay in the text. A map of every step would hold 20 to 35 boxes, too many for short labels, and a copy of the walkthrough's loop picture would not match the document's own sections. The owner chose the stage map.

### The loops come from the walkthrough's loop pictures

Each map draws the loops that the walkthrough already draws for the phase, placed between the stages where the document puts them:

- Explore: the grill asks the next question until no decision is open, inside Decisions; Side work returns to Decisions.
- Propose: Checks and gate correct what fails and check again.
- Build: after Code, the next slice starts again at Tests first (`build.md`, Stage 4).
- Verify: Fix round runs verify once more, back to Repo checks (`verify.md`, Stage 5).
- Pull request and archive: an open finding sends the work back from Merge to Pull request.

The build draws each loop from the text of its stage section. Where that text puts a loop elsewhere, the text wins.

### One file per map, beside the other diagrams

The maps are `diagrams/<phase>-stages.svg`, for example `diagrams/explore-stages.svg`. Every diagram of the documents lives in `diagrams/`, and the site build copies that folder. An inline SVG is not an option: the reference documents are pure Markdown, and GitHub strips an inline SVG.

### The map takes the style of the other diagrams

Each map copies the `<style>` block of `diagrams/per-slice.svg`: the same light and dark tokens and the same box and arrow classes. Labels are short, one line each. The maps are vertical, as the other diagrams of the documents are.

### Classes that a test can read

A stage box is a `<g>` element with the class `d-stage`, which holds the box and one `<text>` with the stage name. A conditional stage adds the class `d-may` to that `<g>`, and the style draws it dashed. A loop arrow is a `<path>` with the class `d-loop`. The order of the stages is the order of their boxes from top to bottom, by the `y` of each box. Class names are the one form that both the style and a test read, so neither depends on a colour or a coordinate.

### The tests read the real repo

The tests go in one new file, `maintainer/test_stage_maps.py`, beside `test_diagrams.py`. They read the five documents and the five maps on the real repo: the stage names and `Runs` rows come from the documents, so a test fails when a document gains, loses or renames a stage and its map does not follow. The owner chose this over a new rule in `check_tree.py` tested on fixture trees.

### The map stands under the stage list

The image goes directly after the numbered stage list, before `## Stage 1`. The map is a picture of that list, so it stands beside it. The end of the document was the other place weighed; there a reader meets it after the detail.

## Risks / Trade-offs

- A loop drawn in the wrong place misleads a reader. The tests check that a loop exists, not where it goes: the result gate's review of the diff checks the place.
- A map with a stage label that wraps reads badly on a narrow screen. Short stage names keep labels to one line.

## Slices

### S1: The stage maps of Explore, Propose and Build
Delivers: Each phase document shows its stage map; A stage map names every stage in order; Only the conditional stages are dashed; A stage map draws a loop; A stage map uses the colour tokens of the diagrams; each for `explore.md`, `propose.md` and `build.md`.
Seam: the test file that reads the real repo, `maintainer/test_stage_maps.py`.
Depends on: none
Done when: the tests of `maintainer/test_stage_maps.py` pass for Explore, Propose and Build, and the check command passes.

### S2: The stage maps of Verify and Pull request and archive
Delivers: the same five scenarios for `verify.md` and `pull-request-and-archive.md`.
Seam: the test file that reads the real repo, `maintainer/test_stage_maps.py`.
Depends on: S1
Done when: the tests of `maintainer/test_stage_maps.py` pass for all five phase documents, and the check command passes.
