# workflow-docs Specification

## Purpose

Defines the three-tier workflow documentation structure (`README.md`, the documents under `docs/reference/`, `workflow.html`), the SVG diagrams under `diagrams/`, interactive progressive disclosure in `workflow.html`, and the automated checks in `maintainer/check_page.py` that keep the documentation consistent.

## Requirements

### Requirement: Page checker validates interactive disclosure
`maintainer/check_page.py` SHALL allow `<details>` elements in `workflow.html`, SHALL require every `<details>` element to hold a `<summary>` child, and SHALL require every `popovertarget` attribute to reference an existing element `id` that carries the `popover` attribute.

#### Scenario: Valid interactive page passes check_page.py
- **GIVEN** an HTML page in the form of the walkthrough with `<details><summary>...</summary>...</details>` blocks and `<button popovertarget="tip-1">` matching `<div id="tip-1" popover>...</div>`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the details and popover checks pass

#### Scenario: Details element without summary fails check_page.py
- **GIVEN** an HTML page containing a `<details>` element with no `<summary>` child
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails and exits non-zero

#### Scenario: Broken popovertarget fails check_page.py
- **GIVEN** an HTML page containing a `popovertarget` whose id does not exist or points to an element without the `popover` attribute
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails and exits non-zero

### Requirement: Horizontal overview diagram for README
The repository SHALL include a compact horizontal overview SVG at `diagrams/the-path-overview.svg` showing all four phases (`Idea`, `Build`, `Verify`, `Ship`) in a wide aspect ratio suitable for the top of `README.md`, using the same light/dark colour tokens as the other diagrams.

#### Scenario: Overview SVG has compact horizontal geometry and valid tokens
- **WHEN** `diagrams/the-path-overview.svg` is parsed as XML
- **THEN** its `viewBox` width is greater than its height, its rendered height is at most 300px, and it labels all four phases

### Requirement: Extreme high-level README overview
`README.md` SHALL open with an extreme high-level overview before the setup instructions: a concise pitch, `diagrams/the-path-overview.svg`, the core rules at a glance, and a reading map to `workflow.html` and `docs/reference/README.md`. Install, repo setup, and update for each supported harness SHALL remain below the overview (with secondary notes folded in `<details>`).

#### Scenario: New reader sees the overview before setup in README.md
- **WHEN** `README.md` is inspected
- **THEN** `diagrams/the-path-overview.svg` and links to `workflow.html` and `docs/reference/README.md` appear before the setup instructions, and `maintainer/check_tree.py` passes

### Requirement: Three levels of the flow
`docs/reference/README.md` SHALL define the three levels of the flow: a phase is one of the four large parts, a stage is a part of a phase with one focus, and a step is one action. It SHALL list each phase with its stages in order, under a heading `## The phases and their stages`. It SHALL say that some skills call a phase a step and that a step command keeps its name. `maintainer/check_tree.py` SHALL fail when the list leaves out a stage.

#### Scenario: The overview lists the phases and their stages
- **WHEN** `docs/reference/README.md` is inspected and `maintainer/check_tree.py` runs on the repo tree
- **THEN** the section `## The phases and their stages` names the four phases in order, and under each phase the name of every stage that the phase document holds, in the same order, and the check passes

#### Scenario: An overview that leaves out a stage fails check_tree.py
- **GIVEN** a copy of the repo tree where the overview's list does not name the stage `Tests first`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/README.md` and the stage, and exits non-zero

### Requirement: Phase documents tell their stages
Each of the four phase documents SHALL hold one section per stage of its phase, under a heading `## Stage <n>: <name>`, numbered from 1 in order. Each stage section SHALL hold a frame, a table with the rows `Runs`, `Goes in`, `Who acts`, `Checks`, `Comes out` and `Stops for the owner` in that order, and the steps of the stage as a numbered list. `maintainer/check_tree.py` SHALL fail on a phase document that breaks this form.

#### Scenario: Each phase document holds its stages in order
- **WHEN** the four phase documents are inspected and `maintainer/check_tree.py` runs on the repo tree
- **THEN** `idea.md` holds the stages Intake, Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks and gate, in that order, with no stage `Test design`, no stage `Side work` and no second `Intake`
- **AND** `build.md` holds the stages Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off, and no stage `Trouble`
- **AND** `verify.md` holds the stages Intake, Repo checks, Review, Report and verdict, Fix round, Result gate and hand-off
- **AND** `ship.md` holds the stages Archive, Pull request, Merge
- **AND** the check passes

#### Scenario: A stage out of order fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` holds the section of `Code` before the section of `Tests first`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md` and the stage, and exits non-zero

#### Scenario: A stage without a frame row fails check_tree.py
- **GIVEN** a copy of the repo tree where one stage section of `docs/reference/verify.md` has no row `Stops for the owner`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/verify.md`, the stage and the row, and exits non-zero

#### Scenario: A stage without a numbered step fails check_tree.py
- **GIVEN** a copy of the repo tree where one stage section of `docs/reference/idea.md` holds no numbered list
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage, and exits non-zero

### Requirement: Phase documents list their stages
Each phase document SHALL hold a stage list before its first stage section: a numbered list with one link per stage section, in order, each with the text `Stage <n>: <name>` and the heading of that section as its target. Before its first stage section it SHALL also link to `README.md#the-phases-and-their-stages`. `maintainer/check_tree.py` SHALL fail on a phase document that breaks this form.

#### Scenario: Each phase document lists its stages before the first stage
- **WHEN** the four phase documents are inspected and `maintainer/check_tree.py` runs on the repo tree
- **THEN** each phase document holds, before its heading `## Stage 1`, a numbered list with one link per stage section, in the order of the stage sections
- **AND** each link has the text `Stage <n>: <name>` and names the heading of that stage section
- **AND** each phase document holds, before its heading `## Stage 1`, a link to `README.md#the-phases-and-their-stages`
- **AND** the check passes

#### Scenario: A phase document without a stage list fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` holds no stage list before its first stage section
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md` and the stage list, and exits non-zero

#### Scenario: A stage list that leaves out a stage fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage list of `docs/reference/verify.md` has no item for the stage `Fix round`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/verify.md` and the stage, and exits non-zero

#### Scenario: A stage list out of order fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage list of `docs/reference/idea.md` holds the item of `Product design` before the item of `Facts`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage list, and exits non-zero

#### Scenario: A phase document without the link to the overview list fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/ship.md` holds no link to `README.md#the-phases-and-their-stages` before its first stage section
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/ship.md` and the link, and exits non-zero

### Requirement: A stage says when it runs
The `Runs` row of each stage frame SHALL start with `Always` or with `Only when`. The stage `Fix round` of Verify SHALL start with `Only when` and name the condition. Every other stage SHALL start with `Always`. `maintainer/check_tree.py` SHALL fail on a `Runs` row that breaks this rule.

#### Scenario: The conditional stages name their condition
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the `Runs` row of `Fix round` starts with `Only when`, each `Runs` row of `build.md` starts with `Always`, and each `Runs` row of `idea.md` starts with `Always`

#### Scenario: A conditional stage marked as always fails check_tree.py
- **GIVEN** a copy of the repo tree where the `Runs` row of the stage `Fix round` in `docs/reference/verify.md` starts with `Always`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/verify.md` and the stage, and exits non-zero

### Requirement: Reference documents are pure Markdown
Each document under `docs/reference/` SHALL be pure Markdown with zero `<details>` elements, and each of its blockquotes SHALL be a GitHub alert (`> [!NOTE]` or `> [!IMPORTANT]`). `maintainer/check_tree.py` SHALL fail on a document that breaks this rule.

#### Scenario: A details element in a reference document fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/setup.md` holds a `<details>` element
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/setup.md` and the line, and exits non-zero

#### Scenario: A blockquote that is no alert fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/other-roads.md` holds a blockquote whose first line is `> **Note:** text`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/other-roads.md` and the line, and exits non-zero

### Requirement: Tree checker reads the reference documents
`maintainer/check_tree.py` SHALL require each fixed phrase in one named document: the phrase on routing commands in `docs/reference/optional-parts.md`, and the other five in `docs/reference/setup.md`. The sentence of `setup.md` on the commands SHALL name the three step commands, `idea`, `build` and `verify`, and setup. It SHALL require a link from the reference documents to `examples/project-rules.md`, `examples/verify.md` and `profiles/TEMPLATE.md`.

#### Scenario: A reference document without its fixed phrase fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/setup.md` does not hold the sentence that names the three step commands
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/setup.md` and the phrase, and exits non-zero

#### Scenario: A setup document that still names four step commands fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/setup.md` names `explore` and `propose` as step commands in that sentence
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/setup.md` and the phrase, and exits non-zero

#### Scenario: No link to the profile template fails check_tree.py
- **GIVEN** a copy of the repo tree where no document under `docs/reference/` links to `profiles/TEMPLATE.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `profiles/TEMPLATE.md` and exits non-zero

### Requirement: Links into this repo's main branch resolve
`maintainer/check_tree.py` SHALL check a link that starts with the `repository` address of `.claude-plugin/plugin.json` followed by `/blob/main/` like a relative link: the path SHALL exist in the public tree, and an anchor SHALL be a heading of the target. The rule SHALL hold for `README.md`, `profiles/TEMPLATE.md` and each document under `docs/reference/`.

#### Scenario: The template links into the reference documents
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and each link of `profiles/TEMPLATE.md` into this repo's main branch names a file of the tree and a heading that the file holds

#### Scenario: A template link to a missing heading fails check_tree.py
- **GIVEN** a copy of the repo tree where `profiles/TEMPLATE.md` links to `docs/reference/idea.md#no-such-heading` on this repo's main branch
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `profiles/TEMPLATE.md`, the line and the link, and exits non-zero

### Requirement: workflow.html walks through one change
`workflow.html` SHALL be a walkthrough of one change for a reader who decides whether to try the kit. It SHALL hold, in this order, a first screen with the id `start`, one screen per phase with the ids `idea`, `build`, `verify` and `ship`, and a closing screen with the id `try-it`. `maintainer/check_page.py` SHALL fail on a page that breaks this order.

#### Scenario: The real page passes as a walkthrough
- **WHEN** `maintainer/check_page.py` runs on `workflow.html` of the repo
- **THEN** every check passes, and the page holds the first screen, the four phase screens in order and the closing screen

#### Scenario: A page without a phase screen fails check_page.py
- **GIVEN** a page that holds the screens `start`, `idea`, `verify`, `ship` and `try-it`, and no screen `build`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `build` and exits non-zero

#### Scenario: Phase screens out of order fail check_page.py
- **GIVEN** a page whose screen `verify` stands before its screen `build`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `verify` and exits non-zero

### Requirement: The first and the closing screen
The first screen SHALL state the promise of the flow in one sentence, show the four phases and link to the first phase. The closing screen SHALL link to the install steps of `README.md` and to `docs/reference/README.md`. `maintainer/check_page.py` SHALL fail on a closing screen without these two links.

#### Scenario: A closing screen without the install link fails check_page.py
- **GIVEN** a page whose closing screen holds no link to `README.md`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `try-it` and exits non-zero

### Requirement: Each phase screen holds a live repo panel
Each phase screen SHALL hold a live repo panel with the steps of the phase in the running example, in order, at least one. Each step SHALL have an id of the form `<phase>-<n>` from 1, such as `idea-1` or `ship-2`, and SHALL hold its text in the page, so that it reads without the script. The panel of a phase SHALL start from the state of the repo at the end of the phase before it. `maintainer/check_page.py` SHALL fail on a panel that breaks this form.

#### Scenario: A phase screen without a panel fails check_page.py
- **GIVEN** a page whose screen `idea` holds no live repo panel
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `idea` and the panel, and exits non-zero

#### Scenario: A step id out of form fails check_page.py
- **GIVEN** a page whose panel of `build` holds the steps `build-1`, `build-3`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `build-3` and exits non-zero

#### Scenario: An empty step fails check_page.py
- **GIVEN** a page whose step `verify-2` holds no text
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `verify-2` and exits non-zero

### Requirement: Each phase screen holds the owner note, a What if and its loop diagram
Each phase screen SHALL hold one note of what the owner does, one "What if" disclosure and the loop diagram of the phase. The "What if" disclosure and the loop diagram SHALL each be a `<details>` element, and the loop diagram SHALL hold one inline SVG. `maintainer/check_page.py` SHALL fail on a phase screen that lacks one of them.

#### Scenario: A phase screen without its loop diagram fails check_page.py
- **GIVEN** a page whose screen `idea` holds no `<details>` element with an inline SVG as its loop diagram
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `idea` and the loop diagram, and exits non-zero

#### Scenario: A phase screen without the owner note fails check_page.py
- **GIVEN** a page whose screen `verify` holds no note of what the owner does
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `verify` and the owner note, and exits non-zero

### Requirement: The script steps through the panel
With its script, the page SHALL show one screen at a time, move between screens with Back and Next, the arrow keys and the hash of a screen (`#build`), and show the steps of a panel one at a time with the hash of a step (`#build-3`). Without its script, the page SHALL be one scroll of every screen with every step shown. The script SHALL stay one inline `<script>` under 120 lines with no network or storage call.

#### Scenario: The panel steps on, by hand
- **WHEN** the maintainer opens `workflow.html#build` in a browser and clicks Next in the panel of `build`
- **THEN** the panel shows the next step, the commits of the phases before it stay shown, and a screenshot of the panel is taken as the evidence of the slice

#### Scenario: The page reads without its script, by hand
- **WHEN** the maintainer opens `workflow.html` in a browser with JavaScript off
- **THEN** the page is one scroll that shows every screen and every step

### Requirement: The page may simplify the reference
`workflow.html` SHALL NOT be kept in step with `docs/reference/` by hand. It MAY leave out and simplify what the reference says, and it SHALL NOT state a rule that the reference contradicts. `maintainer/check_page.py` SHALL NOT require a pointer into the reference, an inline copy of a file of `diagrams/` or a caption of the reference. It SHALL require that each relative link of the page names a file of the tree.

#### Scenario: A page without pointers and figure copies passes check_page.py
- **GIVEN** a page in the form of the walkthrough with no `data-src` attribute and no inline copy of a file of `diagrams/`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check passes

#### Scenario: A relative link to a missing file fails check_page.py
- **GIVEN** a page in the form of the walkthrough with a link `docs/reference/missing.md`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `docs/reference/missing.md` and exits non-zero

### Requirement: Short labels in the vertical diagrams
The vertical SVGs referenced by the documents under `docs/reference/` SHALL use short scannable labels instead of multi-line prose blocks inside boxes, and every diagram SHALL be valid XML. `diagrams/disputed-test.svg` SHALL stay under a viewBox height of 560, and `diagrams/fix-round.svg` under 640.

#### Scenario: The branch SVGs stay short
- **WHEN** `diagrams/disputed-test.svg` and `diagrams/fix-round.svg` are parsed as XML
- **THEN** `disputed-test.svg` has viewBox height under 560 and `fix-round.svg` has viewBox height under 640

### Requirement: The page checker keeps its guardrails
`maintainer/check_page.py` SHALL fail on a page with 2,500 words or more outside SVG. It SHALL keep the token-only colour rule, the no-dash rule, the no-private-word rule, the rules that no id is used twice and that every in-page link resolves, and the page frame with a single inline `<script>` under 120 lines and no network or storage call.

#### Scenario: A page over 2,500 words fails check_page.py
- **GIVEN** an HTML page in the form of the walkthrough with 2,500 words outside SVG
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names the word count and exits non-zero

### Requirement: Each phase document shows its stage map
Each of the four phase documents SHALL show its stage map, `diagrams/<phase>-stages.svg`, as a Markdown image with alt text, after its stage list and before its heading `## Stage 1`. `<phase>` is the file name of the document without `.md`, so the maps are `idea-stages.svg`, `build-stages.svg`, `verify-stages.svg` and `ship-stages.svg`.

#### Scenario: Each phase document shows its stage map
- **WHEN** the four phase documents under `docs/reference/` are read
- **THEN** each holds, after its stage list and before its heading `## Stage 1`, one image whose target is `../../diagrams/<phase>-stages.svg` and whose alt text is not empty
- **AND** each target file exists

### Requirement: A stage map draws the stages and loops of its phase
Each stage map SHALL be valid XML and use the light and dark colour tokens of the other diagrams. It SHALL hold one stage box per stage section of its document, in the order of the document from top to bottom, each with the name of its stage as its label. A stage whose `Runs` row starts with `Only when` SHALL be drawn dashed, and every other stage solid. Each stage map SHALL draw at least one loop of its phase as a back arrow.

#### Scenario: A stage map names every stage in order
- **WHEN** each stage map is parsed and compared with the stage sections of its document
- **THEN** it holds one stage box per stage section, labelled with the name of that stage, ordered from top to bottom as the sections are ordered

#### Scenario: Only the conditional stages are dashed
- **WHEN** the stage boxes of the four stage maps are read
- **THEN** the box of `Fix round` of Verify is dashed, and no other box is dashed

#### Scenario: A stage map draws a loop
- **WHEN** each stage map is parsed
- **THEN** it holds at least one loop arrow

#### Scenario: A stage map uses the colour tokens of the diagrams
- **WHEN** each stage map is parsed
- **THEN** it is valid XML, and its light and dark colour tokens are those of the other files of `diagrams/`

### Requirement: Eight reference documents under docs/reference
The repository SHALL hold the workflow reference as eight Markdown documents under `docs/reference/`: `README.md`, `idea.md`, `build.md`, `verify.md`, `ship.md`, `other-roads.md`, `optional-parts.md` and `setup.md`. `explore.md`, `propose.md` and `pull-request-and-archive.md` SHALL NOT exist. `WORKFLOW.md` SHALL NOT exist or be named outside `openspec/` and `CHANGELOG.md`. `maintainer/check_tree.py` SHALL fail when one of these rules is broken.

#### Scenario: The repo holds the eight documents and no WORKFLOW.md
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, each of the eight documents exists under `docs/reference/`, and `WORKFLOW.md` does not exist

#### Scenario: A missing reference document fails check_tree.py
- **GIVEN** a copy of the repo tree without `docs/reference/verify.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/verify.md` and exits non-zero

#### Scenario: A document of a retired phase fails check_tree.py
- **GIVEN** a copy of the repo tree with a file `docs/reference/explore.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/explore.md` and exits non-zero

#### Scenario: A WORKFLOW.md at the root fails check_tree.py
- **GIVEN** a copy of the repo tree with a file `WORKFLOW.md` at its root
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `WORKFLOW.md` and exits non-zero

#### Scenario: A file that names WORKFLOW.md fails check_tree.py
- **GIVEN** a copy of the repo tree where `README.md` holds the text `WORKFLOW.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `README.md` and the line, and exits non-zero

#### Scenario: A change folder may name WORKFLOW.md
- **GIVEN** a copy of the repo tree where a file under `openspec/` holds the text `WORKFLOW.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check reports no failure for that file

#### Scenario: The changelog may name WORKFLOW.md
- **GIVEN** a copy of the repo tree where `CHANGELOG.md` holds the text `WORKFLOW.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check reports no failure for that file

### Requirement: The four parts are called phases
`README.md`, `profiles/TEMPLATE.md`, `workflow.html`, the documents under `docs/reference/` and the files under `diagrams/` SHALL call the four large parts of the flow phases, named Idea, Build, Verify and Ship. `maintainer/check_tree.py` SHALL fail when one of these files holds `five steps`, `five-step`, `five workflow steps`, `four steps`, `four-step`, or `Step <n>:` with a number from 1 to 5. The names `step command` and `side step` SHALL stay.

#### Scenario: The repo names the four parts as phases
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it reports no failure of this rule, and `docs/reference/setup.md` still holds the words `step command`

#### Scenario: A document that calls a phase a step fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` holds the heading `# Step 3: Build`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md` and the line, and exits non-zero

#### Scenario: A page that tells of five steps fails check_tree.py
- **GIVEN** a copy of the repo tree where `workflow.html` holds the text `five steps`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `workflow.html` and the line, and exits non-zero

### Requirement: The Ship phase document says what Ship does
`docs/reference/ship.md` SHALL say that Ship archives the change first, then pushes the branch, then marks the draft pull request ready for review, and that Ship opens no pull request, because the draft was opened after the plan gate. It SHALL say that no step command starts Ship. `maintainer/check_tree.py` SHALL fail when `ship.md` leaves out the words `ready for review` or says that Ship opens a pull request.

#### Scenario: The Ship document names the draft and the ready mark
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and `docs/reference/ship.md` holds the words `ready for review`, names the order archive, push, ready, and says that Ship opens no pull request

#### Scenario: A Ship document that opens a pull request fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/ship.md` says that Ship opens the pull request
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/ship.md` and the line, and exits non-zero

#### Scenario: A Ship document without the ready mark fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/ship.md` does not hold the words `ready for review`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/ship.md` and the phrase, and exits non-zero

### Requirement: The glossary defines the terms of the flow
`GLOSSARY.md` SHALL define the terms `Idea`, `Parked change`, `Refine` and `Ship`. `maintainer/check_tree.py` SHALL fail when one of the four terms has no definition there.

#### Scenario: The glossary holds the four terms
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and `GLOSSARY.md` defines `Idea`, `Parked change`, `Refine` and `Ship`

#### Scenario: A glossary without a term fails check_tree.py
- **GIVEN** a copy of the repo tree where `GLOSSARY.md` holds no definition of `Parked change`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `GLOSSARY.md` and the term `Parked change`, and exits non-zero

### Requirement: The reference documents link to the skills and have no word limit
The documents under `docs/reference/` SHALL keep the rules of the flow and its optional parts, and SHALL give exact shell check lines, git trailer syntax and JSON fields by a relative link to the owning file under `skills/`. `maintainer/check_tree.py` SHALL check every relative link of every reference document. The reference documents SHALL have no word limit: `maintainer/check_tree.py` SHALL NOT fail on the number of words that they hold.

#### Scenario: The reference documents link to the owning skill files
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the reference documents link to at least four files under `skills/` in at least three skill folders

#### Scenario: A link to a missing skill file fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` links to `../../skills/slice-build/MISSING.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md`, the line and the link, and exits non-zero

#### Scenario: A link to a missing heading fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/README.md` links to `build.md#no-such-heading`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/README.md`, the line and the link, and exits non-zero

#### Scenario: Reference documents of any size pass check_tree.py
- **GIVEN** a copy of the repo tree where the documents under `docs/reference/` hold 19,166 words or more together
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check passes and names no word count

### Requirement: The reference of the Idea phase tells the test work of each level
`docs/reference/idea.md` SHALL tell the test work of the Idea phase at the stage that does it: the critical behaviours at `Product design`, the seam map at `Architecture design`, the interface sheet at `Program design`, and at `Slices and tests` that a slice names a row of the seam map. `maintainer/check_tree.py` SHALL fail when one of these stages does not hold its words, whatever their case.

#### Scenario: Each stage holds its words
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the stages Product design, Architecture design, Program design and Slices and tests of `idea.md` hold the words `critical behaviour`, `seam map`, `interface sheet` and `seam map`

#### Scenario: Words with a capital letter count
- **GIVEN** a copy of the repo tree where the stage `Architecture design` of `docs/reference/idea.md` holds `Seam map` with a capital letter and in no other form
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check passes

#### Scenario: A stage Architecture design without the seam map fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage `Architecture design` of `docs/reference/idea.md` does not hold the words `seam map`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage, and exits non-zero

#### Scenario: A stage Program design without the interface sheet fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage `Program design` of `docs/reference/idea.md` does not hold the words `interface sheet`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage, and exits non-zero

### Requirement: Trouble is a section of the reference of the build and no stage
`docs/reference/build.md` SHALL hold a section `## Trouble` after its last stage section, which says what the build does when a step fails and from which stages it starts. The stage list SHALL not link it, and no stage frame SHALL be written for it. `maintainer/check_tree.py` SHALL fail when `build.md` holds Trouble as a stage.

#### Scenario: Trouble after the stages
- **WHEN** `docs/reference/build.md` is read and `maintainer/check_tree.py` runs on the repo tree
- **THEN** the document holds the section `## Trouble` after the section of the stage Report and hand-off, its stage list holds no item for Trouble, and the check passes

#### Scenario: Trouble written as a stage fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` holds a section `## Stage 5: Trouble`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md` and the stage, and exits non-zero

### Requirement: The reference of the Idea phase names the test strategy document
The stage Architecture design of `docs/reference/idea.md` SHALL name the test strategy document of a repo as what the seam map and the critical marks read, and SHALL say that the Idea phase proposes an edit of the document when a change brings something new.

#### Scenario: The stage names the document
- **WHEN** the stage Architecture design of `docs/reference/idea.md` is read
- **THEN** it names the test strategy document, what the seam map takes from it, and the edits that the Idea phase proposes
