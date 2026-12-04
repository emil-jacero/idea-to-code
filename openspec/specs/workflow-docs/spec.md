# workflow-docs Specification

## Purpose

Defines the three-tier workflow documentation structure (`README.md`, the documents under `docs/reference/`, `workflow.html`), the SVG diagrams under `diagrams/`, interactive progressive disclosure in `workflow.html`, and the automated checks in `maintainer/check_page.py` that keep the documentation consistent.

## Requirements

### Requirement: Page checker validates interactive disclosure
`maintainer/check_page.py` SHALL allow `<details>` elements in `workflow.html`, SHALL require every `<details>` element to hold a `<summary>` child, and SHALL require every `popovertarget` attribute to reference an existing element `id` that carries the `popover` attribute. It SHALL keep the 4,900-word limit outside SVG, the token-only colour rule, the no-dash rule, the no-private-word rule, and the no-network/no-storage script bans, allowing a single inline `<script>` under 120 lines.

#### Scenario: Valid interactive page passes check_page.py
- **GIVEN** an HTML page with `<details><summary>...</summary>...</details>` blocks and `<button popovertarget="tip-1">` matching `<div id="tip-1" popover>...</div>`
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

### Requirement: Page checker scopes inline SVG parity to WORKFLOW.md figures
`maintainer/check_page.py` Check 10 SHALL verify 1:1 inline SVG parity only for the diagrams referenced by `WORKFLOW.md` (with `<style>` removed), so a standalone overview SVG used only by `README.md` does not cause Check 10 to fail.

#### Scenario: Standalone README overview SVG does not fail Check 10
- **GIVEN** `diagrams/the-path-overview.svg` exists in `diagrams/` and is linked from `README.md` but not from `WORKFLOW.md`
- **WHEN** `maintainer/check_page.py` runs on `workflow.html`
- **THEN** Check 10 verifies all figures referenced in `WORKFLOW.md` and passes without requiring `the-path-overview.svg` inline in `workflow.html`

#### Scenario: Out-of-sync WORKFLOW.md inline SVG fails Check 10
- **GIVEN** an inline SVG in `workflow.html` that differs from its matching `diagrams/<name>.svg` file (after removing `<style>`)
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** Check 10 fails and exits non-zero

### Requirement: Horizontal overview diagram for README
The repository SHALL include a compact horizontal overview SVG at `diagrams/the-path-overview.svg` showing all five steps (`Explore`, `Propose`, `Build`, `Verify`, `Pull request and archive`) in a wide aspect ratio suitable for the top of `README.md`, using the same light/dark colour tokens as the other diagrams.

#### Scenario: Overview SVG has compact horizontal geometry and valid tokens
- **WHEN** `diagrams/the-path-overview.svg` is parsed as XML
- **THEN** its `viewBox` width is greater than its height, its rendered height is at most 300px, and it labels all five steps

### Requirement: Simplified vertical workflow diagrams
The vertical SVGs referenced by `WORKFLOW.md` and `workflow.html` SHALL use short scannable labels instead of multi-line prose blocks inside boxes, reducing the height of `diagrams/disputed-test.svg` and `diagrams/fix-round.svg` while keeping every diagram valid XML with matching inline copies in `workflow.html`.

#### Scenario: Simplified branch SVGs are shorter and synced with workflow.html
- **WHEN** `diagrams/disputed-test.svg` and `diagrams/fix-round.svg` are inspected and `maintainer/check_page.py` runs
- **THEN** `disputed-test.svg` has viewBox height under 560, `fix-round.svg` has viewBox height under 640, and Check 10 passes with inline copies synced in `workflow.html`

### Requirement: Extreme high-level README overview
`README.md` SHALL open with an extreme high-level overview before the setup instructions: a concise pitch, `diagrams/the-path-overview.svg`, the core rules at a glance, and a reading map to `workflow.html` and `WORKFLOW.md`. Install, repo setup, and update for each supported harness SHALL remain below the overview (with secondary notes folded in `<details>`).

#### Scenario: New reader sees the overview before setup in README.md
- **WHEN** `README.md` is inspected
- **THEN** `diagrams/the-path-overview.svg` and links to `workflow.html` and `WORKFLOW.md` appear before the setup instructions, and `maintainer/check_tree.py` passes

### Requirement: Pure-Markdown happy-path-first WORKFLOW.md
`WORKFLOW.md` SHALL stay pure Markdown with zero `<details>` elements. Each step in chapter 2 SHALL open with a compact summary table in place of the six-field prose header, present the happy path before edge-case stops and notes, and style callouts with GitHub alerts (`> [!NOTE]` or `> [!IMPORTANT]`).

#### Scenario: WORKFLOW.md is pure Markdown with summary tables and GitHub alerts
- **WHEN** `WORKFLOW.md` is inspected
- **THEN** it contains zero `<details>` tags, each of the five steps in chapter 2 has a Markdown summary table, callouts use GitHub alert syntax, and `maintainer/check_tree.py` passes

### Requirement: Low-level skill mechanics linked to skills
`WORKFLOW.md` SHALL keep normative workflow rules and optional parts while trimming duplicated low-level skill mechanics (such as exact shell check lines, git trailer command syntax, and detailed JSON field mechanics) into concise summaries with relative links to the owning files under `skills/`.

#### Scenario: WORKFLOW.md is noticeably shorter and links to skills
- **WHEN** `WORKFLOW.md` is inspected and `maintainer/check_tree.py` runs
- **THEN** `WORKFLOW.md` links to the owning skill files under `skills/`, all relative links resolve in `check_tree.py` Check c, and `WORKFLOW.md` is shorter than its prior 19,166-word baseline

### Requirement: Interactive tooltips and collapsible disclosure in workflow.html
`workflow.html` SHALL show the happy path at rest on the Flow spine and fold secondary details behind native controls readable without JavaScript: `popover` tooltips (`<button popovertarget>` + `popover`) for inline terms, and `<details>`/`<summary>` for NOTE/Optional/Open callouts and exception stops. Its inline `<script>` SHALL add `Expand all / Collapse all` and auto-open `<details>` ancestors on `#anchor` navigation.

#### Scenario: workflow.html uses native popovers and collapsible details and passes checks
- **WHEN** `workflow.html` is inspected and `maintainer/check_page.py` runs
- **THEN** `workflow.html` contains native `popover` tooltips and `<details>` NOTE/stop blocks, includes an expand/collapse control in its inline script, stays under 4,900 words outside SVG, and passes every check of `maintainer/check_page.py`

### Requirement: Expandable If branch cards with SVG parity
In `workflow.html`, the `If` side routes (`side step`, `term/ADR`, `disputed test`, and `fix round`) SHALL be rendered as collapsible `<details>` cards on the Flow spine that expand on click to show their simplified inline SVG (matching `diagrams/*.svg` 1:1) beside interactive popovers and NOTE blocks.

#### Scenario: If branch cards are collapsible details holding synced SVGs
- **WHEN** `workflow.html` is inspected
- **THEN** `#p-side-step`, `#p-records`, `#a-disputed-test`, and `#the-fix-round` are `<details>` elements with `<summary>` headings, `#a-disputed-test` and `#the-fix-round` hold their synced inline SVGs, and `maintainer/check_page.py` Check 2, Check 3, and Check 10 pass
