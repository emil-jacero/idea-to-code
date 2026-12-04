# Tasks

## 1. Page checker rules for interactive disclosure and overview SVG

- [x] 1.1 Update `maintainer/check_page.py` Check 5 to allow `<details>` elements while requiring a `<summary>` child in every `<details>` and requiring every `popovertarget` to resolve to an existing element `id` with a `popover` attribute; verify via `python3 -m unittest` fixture tests for valid and broken pages.
- [x] 1.2 Update `maintainer/check_page.py` Check 10 to scope inline SVG parity to figures referenced in `WORKFLOW.md` (allowing standalone `diagrams/the-path-overview.svg`) and raise Check 9's `<script>` line cap to 120 lines while keeping word, colour, dash, private-word, and no-network/no-storage checks; verify via `python3 -m unittest` and `python3 -I maintainer/check_page.py`.
- [x] 1.3 Update `maintainer/README.md` to describe the updated `check_page.py` rules and the `python3 -m unittest` test command; verify by running `python3 -m unittest`.

## 2. Simplified workflow SVGs and horizontal README overview SVG

- [x] 2.1 Create `diagrams/the-path-overview.svg` as a compact horizontal five-step diagram (`width > height`, rendered height <= 300px) using the repo's light/dark CSS tokens and valid XML; verify via `python3 -m unittest` SVG geometry and XML tests.
- [x] 2.2 Simplify `diagrams/disputed-test.svg` (viewBox height < 560), `diagrams/fix-round.svg` (viewBox height < 640), `diagrams/the-path.svg`, and redundant legends where helpful while preserving valid SVG, light/dark tokens, and concise labels; sync the updated SVGs (minus `<style>`) into `workflow.html` and verify with `python3 -m unittest`, `python3 -I maintainer/check_page.py`, and `python3 -I -B maintainer/check_tree.py`.

## 3. Extreme high-level README overview with setup below

- [ ] 3.1 Rewrite the opening of `README.md` with an extreme high-level overview (short pitch, embedded `diagrams/the-path-overview.svg`, the core rules at a glance, and a reading map to `workflow.html` and `WORKFLOW.md`) placed before the setup instructions; verify via `python3 -m unittest`.
- [ ] 3.2 Keep install, repo setup, and update for Claude Code and `agy` below the overview (folding secondary setup details into `<details>` blocks) and update the "Edit this repo" rules for the interactive page; verify with `python3 -m unittest` and `python3 -I -B maintainer/check_tree.py`.

## 4. Restructured pure-Markdown WORKFLOW.md

- [ ] 4.1 Restructure chapter 2 steps in `WORKFLOW.md` to replace six-field prose headers with compact summary tables, present the happy path before edge-case stops and notes, and style callouts with GitHub alerts (`> [!NOTE]`, `> [!IMPORTANT]`) with zero `<details>` tags while preserving existing heading anchors and `*Figure:*` captions; verify via `python3 -m unittest`.
- [ ] 4.2 Trim duplicated low-level skill mechanics (shell check lines, trailer command syntax, detailed JSON schema mechanics) in `WORKFLOW.md` into concise summaries with relative links to `skills/` (reducing total word count below 19,166); verify with `python3 -m unittest`, `python3 -I -B maintainer/check_tree.py`, and `python3 -I maintainer/check_page.py`.

## 5. Interactive workflow.html with tooltips and collapsible NOTE and branch blocks

- [ ] 5.1 Refactor `workflow.html` to keep the happy path visible at rest on the Flow spine, add native HTML `popover` tooltips (`<button popovertarget>` + matching `popover` elements) for inline terms and micro-rules, and fold NOTE/Optional/Open callouts and exception-stop bars into styled `<details>`/`<summary>` blocks; verify via `python3 -m unittest` and `python3 -I maintainer/check_page.py`.
- [ ] 5.2 Convert `#p-side-step`, `#p-records`, `#a-disputed-test`, and `#the-fix-round` in `workflow.html` into collapsible `<details>` cards holding the synced simplified SVGs beside interactive popovers and notes; verify Check 2, Check 3, Check 5, and Check 10 pass in `python3 -I maintainer/check_page.py`.
- [ ] 5.3 Update the single inline `<script>` (under 120 lines, zero network/storage) and CSS in `workflow.html` to add an `Expand all / Collapse all` toggle, auto-open folded `<details>` ancestors on `#hash` navigation, and preserve readability with JS disabled and in print; verify with `python3 -m unittest`, `python3 -I maintainer/check_page.py`, and `python3 -I -B maintainer/check_tree.py`.

## Workflow follow-up

- Run `/idea-to-code:verify simplify-workflow-docs` in a fresh session after the build completes.
- Open a pull request from the working branch and archive the change on the PR.
