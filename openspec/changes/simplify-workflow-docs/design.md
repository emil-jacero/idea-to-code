# Design

## Context

See `proposal.md` for motivation. Current baseline measured in the repo:

- `README.md`: 2,710 words, opens with status, file table, glossary, and an 8-step setup section; no visual overview of the five-step path. `openspec/specs/harness-support/spec.md` requires `README.md` and `WORKFLOW.md` to cover install, repo setup, and update for Claude Code and `agy`. `maintainer/check_tree.py` Check 8 requires six fixed phrases verbatim in `README.md` and six in `WORKFLOW.md`, plus links from `WORKFLOW.md` to `examples/project-rules.md`, `examples/verify.md`, and `profiles/TEMPLATE.md`.
- `WORKFLOW.md`: 19,166 words (chapter 2 alone is 10,652 words), 57 headings, 59 flat blockquotes, six-field prose headers per step, and duplicated low-level mechanics already maintained in `skills/`.
- `workflow.html`: 4,535 words outside SVG (limit 4,900), 7 inline SVGs, 73-line script (cap < 80). `maintainer/check_page.py` Check 5 currently forbids `<details>`, Check 2 requires all `WORKFLOW.md` heading anchors as unique `id`s, Check 4 requires every `data-src` to match a `WORKFLOW.md` heading anchor, Check 10 checks every `diagrams/*.svg` file inline in `workflow.html`, and Check 10b requires exact caption parity with `WORKFLOW.md`.
- `diagrams/`: 7 vertical SVGs (`viewBox` width 336). `the-path.svg` is 900px tall; `disputed-test.svg` (880px) and `fix-round.svg` (980px) pack 4 to 7 lines of prose inside boxes; `per-slice.svg` and `slice-without-specs.svg` repeat a 70px bottom legend.
- Tooling: Python 3 stdlib only (no `pytest`, no `playwright`, no build pipeline).

## Goals / Non-Goals

**Goals:**
- Establish a clear three-tier reading ladder: extreme high-level `README.md` (with setup below), pure-Markdown happy-path-first `WORKFLOW.md` (with low-level mechanics linked to `skills/`), and interactive `workflow.html` (happy path visible at rest, details behind native popovers and collapsible `<details>` blocks).
- Simplify the prose-heavy SVGs in `diagrams/` and add a compact horizontal `diagrams/the-path-overview.svg` for `README.md`.
- Preserve 1:1 parity between `diagrams/*.svg` referenced in `WORKFLOW.md` and inline SVGs in `workflow.html`.
- Keep `workflow.html` offline-capable, zero-dependency, and readable with JavaScript disabled.
- Keep all `openspec/specs/harness-support/spec.md` requirements and `maintainer/check_tree.py` checks green.

**Non-Goals:**
- Introducing a static site generator, Markdown-to-HTML compiler, or JS framework.
- Changing any skill behavior or text under `skills/`.
- Moving install/setup/update out of `README.md` into a separate `SETUP.md`.
- Adding HTML `<details>` tags inside `WORKFLOW.md`.
- Replacing inline branch SVGs in `workflow.html` with separate JS-driven diagram widgets that diverge from `diagrams/*.svg`.

## Decisions

**Keep setup in `README.md` below the high-level overview.** Opening `README.md` with a short pitch, `diagrams/the-path-overview.svg`, three core rules, and a reading map solves the "understand at a glance" goal while keeping install, repo setup, and update below (with secondary setup notes folded in `<details>`). Alternative: move setup to `SETUP.md`. Rejected because it requires changing `openspec/specs/harness-support/spec.md` and adds an extra click during repo onboarding.

**Add a compact horizontal `diagrams/the-path-overview.svg` for `README.md` and simplify the seven vertical SVGs.** A horizontal strip (~840x200) fits GitHub README reading width without scrolling, whereas vertical `the-path.svg` (336x720) fits `workflow.html`'s two-column layout. Trimming multi-line box prose in `disputed-test.svg` and `fix-round.svg` cuts their heights substantially and shifts detailed prose into `WORKFLOW.md` text and `workflow.html` popovers/notes. Alternative: reuse vertical `the-path.svg` in `README.md` or use a text-only table. Rejected to give `README.md` an at-a-glance visual without a 600px+ vertical scroll.

**Use native HTML `<details>` and Popover API (`popover` + `<button popovertarget>`) in `workflow.html`.** Native `<details>` folds NOTE/Optional/Open callouts, exception-stop lists, and `If` branch cards (`#p-side-step`, `#p-records`, `#a-disputed-test`, `#the-fix-round`) with zero JS. Native `popover` provides click/keyboard/touch tooltips that can hold links and fall back cleanly without JS. A small inline `<script>` (under 120 lines, zero network/storage) adds `Expand all / Collapse all` and auto-opens folded `<details>` ancestors when following `#hash` links across views. Alternative: custom JS accordion/tooltip widgets or CSS `:hover`-only tooltips. Rejected because `:hover` breaks on touch/keyboard and custom widgets fail when JS is disabled.

**Keep `WORKFLOW.md` pure Markdown with preserved heading anchors.** Each step in chapter 2 opens with a compact summary table, presents the happy path first, groups edge-case stops and notes below using GitHub alerts (`> [!NOTE]`, `> [!IMPORTANT]`), and links low-level mechanics to `skills/`. Preserving the existing heading anchors and `*Figure:*` captions ensures `README.md` links and `maintainer/check_page.py` stay green across slices. Alternative: embed `<details>` tags inside `WORKFLOW.md`. Rejected to keep `WORKFLOW.md` clean in editors, terminals, and agent reads while reserving interactive folding for `workflow.html`.

**Update `maintainer/check_page.py` to enforce interactive integrity.** Replace Check 5 (`no details element`) with `<details>`/`<summary>` and `popovertarget` target-id/attribute validation, scope Check 10 inline SVG parity to figures referenced in `WORKFLOW.md`, keep the 4,900-word limit outside SVG, and raise Check 9's script line cap from 80 to 120 lines. Alternative: drop Checks 5, 9, and 10. Rejected because automated guardrails prevent silent broken popovers and SVG drift.

**Use a Python stdlib `unittest` suite as the test seam.** A zero-dependency test module under `maintainer/` invokes `maintainer/check_page.py` and `maintainer/check_tree.py` against synthetic fixture pages (testing failure modes of the new rules) and against the real repo tree. Alternative: run the CLI scripts by hand with no `unittest` file. Rejected because `slice-build` needs reproducible red-then-green locked tests.

## Risks / Trade-offs

- [Native `popover` positioning without CSS Anchor Positioning in older browsers defaults to viewport center] -> Style `[popover]` cleanly as a compact floating card with clear border, shadow, and close affordance so centered fallback looks intentional, with optional lightweight JS placement near the trigger button within the 120-line script budget.
- [Trimming `WORKFLOW.md` could accidentally drop a fixed phrase or link checked by `check_tree.py`, or alter a heading anchor expected by `workflow.html`] -> Keep existing `WORKFLOW.md` heading anchors and `*Figure:*` captions intact in S4, and verify with `check_tree.py` and `check_page.py` on every slice.
- [Simplifying `diagrams/*.svg` in S2 while `workflow.html` still embeds the old SVGs would fail Check 10] -> S2 updates both `diagrams/*.svg` and their inline copies in `workflow.html` together so Check 10 passes at the end of S2.
- [Automated `unittest` tests cannot verify live browser visual layout or interactive click UX] -> Keep all color tokens, no-JS layout rules, and print CSS clean, and note manual browser inspection as a final verification check.

## Migration Plan

All work lands on a separate working branch (`simplify-workflow-docs`). No user migration is needed: existing `WORKFLOW.md` anchors, `README.md` setup flows for Claude Code and `agy`, and all plugin skills remain compatible. Rollback is reverting the branch or PR.

## Slices

### S1: Page checker rules for interactive disclosure and overview SVG
Delivers: scenarios Valid interactive page passes check_page.py, Details element without summary fails check_page.py, Broken popovertarget fails check_page.py, Standalone README overview SVG does not fail Check 10, Out-of-sync WORKFLOW.md inline SVG fails Check 10
Seam: Python stdlib `unittest` suite (`python3 -m unittest`) invoking `maintainer/check_page.py` against synthetic fixture pages and the real repo tree
Depends on: none
Done when: `maintainer/check_page.py` allows `<details>` with `<summary>`, rejects `<details>` without `<summary>`, rejects broken `popovertarget` references, scopes Check 10 to figures referenced in `WORKFLOW.md`, raises Check 9's script cap to 120 lines while keeping word/colour/dash/leak/no-network checks, `maintainer/README.md` reflects the updated checks, and `python3 -m unittest` passes

### S2: Simplified workflow SVGs and horizontal README overview SVG
Delivers: scenarios Overview SVG has compact horizontal geometry and valid tokens, Simplified branch SVGs are shorter and synced with workflow.html
Seam: Python stdlib `unittest` suite (`python3 -m unittest`) checking SVG XML/dimensions and invoking `maintainer/check_page.py` and `maintainer/check_tree.py`
Depends on: S1
Done when: `diagrams/the-path-overview.svg` exists as a compact horizontal five-step diagram (`width > height`, rendered height <= 300px), `diagrams/disputed-test.svg` (viewBox height < 560), `diagrams/fix-round.svg` (viewBox height < 640), and `diagrams/the-path.svg` are simplified with short scannable labels and synced into `workflow.html`, and `python3 -m unittest`, `check_page.py`, and `check_tree.py` pass

### S3: Extreme high-level README overview with setup below
Delivers: scenario New reader sees the overview before setup in README.md
Seam: Python stdlib `unittest` suite (`python3 -m unittest`) checking `README.md` structure and invoking `maintainer/check_tree.py`
Depends on: S2
Done when: `README.md` opens with a short pitch, embeds `diagrams/the-path-overview.svg`, states the core rules at a glance, and links to `workflow.html` and `WORKFLOW.md` before the setup section; keeps install, repo setup, and update for Claude Code and `agy` below (with secondary notes folded in `<details>`); updates the "Edit this repo" rules for the new interactive page; and `python3 -m unittest` and `check_tree.py` pass

### S4: Restructured pure-Markdown WORKFLOW.md
Delivers: scenarios WORKFLOW.md is pure Markdown with summary tables and GitHub alerts, WORKFLOW.md is noticeably shorter and links to skills
Seam: Python stdlib `unittest` suite (`python3 -m unittest`) checking `WORKFLOW.md` structure and invoking `maintainer/check_tree.py` and `maintainer/check_page.py`
Depends on: S2
Done when: `WORKFLOW.md` contains zero `<details>` tags, replaces each chapter 2 step's six-field prose header with a compact summary table, presents the happy path before edge-case stops and notes using GitHub alerts (`> [!NOTE]` / `> [!IMPORTANT]`), trims low-level skill mechanics into relative links to `skills/` (reducing word count below 19,166), preserves existing heading anchors and `*Figure:*` captions, and `python3 -m unittest`, `check_tree.py`, and `check_page.py` pass

### S5: Interactive workflow.html with tooltips and collapsible NOTE and branch blocks
Delivers: scenarios workflow.html uses native popovers and collapsible details and passes checks, If branch cards are collapsible details holding synced SVGs
Seam: Python stdlib `unittest` suite (`python3 -m unittest`) checking `workflow.html` disclosure markup and invoking `maintainer/check_page.py` and `maintainer/check_tree.py`
Depends on: S1, S2, S4
Done when: `workflow.html` uses native `popover` tooltips (`<button popovertarget>` + matching `popover` elements) for inline terms/rules, folds NOTE/Optional/Open callouts, exception-stop bars, and `#p-side-step`, `#p-records`, `#a-disputed-test`, `#the-fix-round` into `<details>` cards with `<summary>` headings, adds an `Expand all / Collapse all` control and `#hash` ancestor `<details>` auto-open in the single inline `<script>` (under 120 lines, readable without JS), stays under 4,900 words outside SVG, and passes `python3 -m unittest`, `check_page.py`, and `check_tree.py`
