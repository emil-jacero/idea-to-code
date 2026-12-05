## ADDED Requirements

### Requirement: workflow.html walks through one change
`workflow.html` SHALL be a walkthrough of one change for a reader who decides whether to try the kit. It SHALL hold, in this order, a first screen with the id `start`, one screen per phase with the ids `explore`, `propose`, `build`, `verify` and `pull-request-and-archive`, and a closing screen with the id `try-it`. `maintainer/check_page.py` SHALL fail on a page that breaks this order.

#### Scenario: The real page passes as a walkthrough
- **WHEN** `maintainer/check_page.py` runs on `workflow.html` of the repo
- **THEN** every check passes, and the page holds the first screen, the five phase screens in order and the closing screen

#### Scenario: A page without a phase screen fails check_page.py
- **GIVEN** a page that holds the screens `start`, `explore`, `propose`, `verify`, `pull-request-and-archive` and `try-it`, and no screen `build`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `build` and exits non-zero

#### Scenario: Phase screens out of order fail check_page.py
- **GIVEN** a page whose screen `verify` stands before its screen `build`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `verify` and exits non-zero

### Requirement: The first and the closing screen
The first screen SHALL state the promise of the flow in one sentence, show the five phases and link to the first phase. The closing screen SHALL link to the install steps of `README.md` and to `docs/reference/README.md`. `maintainer/check_page.py` SHALL fail on a closing screen without these two links.

#### Scenario: A closing screen without the install link fails check_page.py
- **GIVEN** a page whose closing screen holds no link to `README.md`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `try-it` and exits non-zero

### Requirement: Each phase screen holds a live repo panel
Each phase screen SHALL hold a live repo panel with the steps of the phase in the running example, in order, at least one. Each step SHALL have an id of the form `<phase>-<n>` from 1, and SHALL hold its text in the page, so that it reads without the script. The panel of a phase SHALL start from the state of the repo at the end of the phase before it. `maintainer/check_page.py` SHALL fail on a panel that breaks this form.

#### Scenario: A phase screen without a panel fails check_page.py
- **GIVEN** a page whose screen `propose` holds no live repo panel
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `propose` and the panel, and exits non-zero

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
- **GIVEN** a page whose screen `explore` holds no `<details>` element with an inline SVG as its loop diagram
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `explore` and the loop diagram, and exits non-zero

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

## MODIFIED Requirements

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

## REMOVED Requirements

### Requirement: Simplified vertical workflow diagrams
**Reason**: The page no longer holds inline copies of the files of `diagrams/`.
**Migration**: The requirement Short labels in the vertical diagrams keeps the height limits without the copies.

### Requirement: Interactive tooltips and collapsible disclosure in workflow.html
**Reason**: The page is no longer a Flow spine with tabs and an Expand all control.
**Migration**: The requirements workflow.html walks through one change, Each phase screen holds a live repo panel, Each phase screen holds the owner note, a What if and its loop diagram, and The script steps through the panel state the new form.

### Requirement: Expandable If branch cards with SVG parity
**Reason**: The branches move into the "What if" disclosure and the loop diagram of each phase; the page holds no copies of the files of `diagrams/`.
**Migration**: The full branches stay in `docs/reference/build.md` and `docs/reference/verify.md`, with their figures.

### Requirement: Page pointers name reference documents
**Reason**: The page no longer mirrors the reference, so no pointer ties a section to a heading.
**Migration**: The closing screen links into `docs/reference/README.md`; the requirement The page may simplify the reference states the new rule.

### Requirement: Page checker scopes inline SVG parity to reference document figures
**Reason**: The page draws its own loop diagrams and holds no copy of a file of `diagrams/`.
**Migration**: None. The figures stay in the reference documents.
