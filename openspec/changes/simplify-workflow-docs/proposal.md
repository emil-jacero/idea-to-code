# Proposal

## Why

The three reader-facing workflow documents carry overlapping prose and make it hard to scan the flow at the right level of detail. `README.md` (2,710 words) opens with status and setup walls without showing the five-step path at a glance; `WORKFLOW.md` (19,166 words) interleaves happy-path steps with exception stops, optional hooks, and low-level skill mechanics; and `workflow.html` forbids folding, so rare owner stops and tall prose-filled branch diagrams crowd the main Flow spine.

## What Changes

- Add an extreme high-level overview at the top of `README.md`: a short pitch, a compact horizontal overview SVG (`diagrams/the-path-overview.svg`), the three core rules, and a reading map to `workflow.html` and `WORKFLOW.md`. Keep install, repo setup, and update below the overview, folding secondary notes into collapsible blocks.
- Restructure `WORKFLOW.md` in pure Markdown (zero `<details>` tags): compact step summary tables, happy-path-first sections with edge-case stops and notes grouped below each step, GitHub alerts (`> [!NOTE]`, `> [!IMPORTANT]`), and low-level skill mechanics trimmed into links to `skills/`.
- Make `workflow.html` interactive while staying readable without JavaScript: native HTML Popover tooltips (`popover` + `<button popovertarget>`) for inline terms and micro-rules, native `<details>` blocks for NOTE/Optional/Open callouts, exception-stop bars, and collapsible `If` branch cards (`disputed test`, `fix round`, `side step`, `term/ADR`), plus an `Expand all / Collapse all` control and hash-target ancestor auto-open in the inline script.
- Simplify the seven vertical SVGs in `diagrams/` (trimming multi-line box prose in `disputed-test.svg` and `fix-round.svg`, tightening `the-path.svg`, and dropping redundant legends where appropriate) and add `diagrams/the-path-overview.svg` for `README.md`.
- Update `maintainer/check_page.py` to replace Check 5 (`no details element`) with `<details>`/`<summary>` and `popovertarget` integrity checks, scope Check 10 inline SVG parity to figures referenced in `WORKFLOW.md`, and raise Check 9's script line cap modestly if needed while preserving all no-network and no-storage bans.
- Add a zero-dependency Python stdlib `unittest` suite exercising `maintainer/check_page.py` and `maintainer/check_tree.py` against synthetic fixture pages and the real repository tree.

## Capabilities

### New Capabilities

- `workflow-docs`: Defines the three-tier workflow documentation structure (`README.md`, `WORKFLOW.md`, `workflow.html`), SVG diagram simplification and parity rules, interactive progressive disclosure behavior, and page-checker validation rules.

### Modified Capabilities

<!-- None. Existing `harness-support` requirements stay satisfied because install, repo setup, and update for Claude Code and `agy` remain in `README.md` and `WORKFLOW.md`. -->

## Impact

- Documentation: `README.md`, `WORKFLOW.md`, `workflow.html`, `maintainer/README.md`
- Diagrams: `diagrams/the-path-overview.svg` (new) and simplified `diagrams/*.svg` (seven existing files)
- Tooling and tests: `maintainer/check_page.py`, new Python stdlib `unittest` tests under `maintainer/`
- Specs: adds `openspec/specs/workflow-docs/spec.md`; no breaking change to `openspec/specs/harness-support/spec.md` or plugin skills under `skills/`
