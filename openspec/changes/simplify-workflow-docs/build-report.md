# Build Report: simplify-workflow-docs

Base: main
Project rules: defaults
Check command: none

## Slices and commits

### S1: Page checker rules for interactive disclosure and overview SVG
- `f20dc4b` `test(check-page): cover interactive disclosure, parity and script cap` (`Tests-For: S1`)
- `bd2a9fe` `feat(check-page): validate interactive disclosure and scoped SVG parity`

### S2: Simplified workflow SVGs and horizontal README overview SVG
- `edffa02` `test(diagrams): cover overview geometry and simplified branch SVGs` (`Tests-For: S2`)
- `e36156d` `feat(diagrams): add horizontal overview SVG and simplify workflow SVGs`

### S3: Extreme high-level README overview with setup below
- `73fe5cd` `test(readme): cover high-level overview before setup and edit rules` (`Tests-For: S3`)
- `7b63c76` `docs(readme): add high-level overview before setup and edit rules`

### S4: Restructured pure-Markdown WORKFLOW.md
- `2f85461` `test(workflow-md): cover summary tables, alerts, skill links and length` (`Tests-For: S4`)
- `9a26df4` `test(workflow-md): guard happy-path assertion message against None` (`Tests-For: S4`)
- `4f18d27` `docs(workflow): restructure steps with tables, alerts and skill links`

### S5: Interactive workflow.html with tooltips and collapsible NOTE and branch blocks
- `a2c2e8d` `test(workflow-html): cover popovers, details blocks and script controls` (`Tests-For: S5`)
- `eaf5b5c` `feat(workflow-html): add native popovers and collapsible details`

## Assumptions

### S1
- **Test discovery under `maintainer/`** (Question: How should `python3 -m unittest` run from the repo root discover tests placed under `maintainer/`?): Added an empty `maintainer/__init__.py` so `unittest` discovery recurses into `maintainer/` while `maintainer/check_tree.py` continues ignoring `maintainer/`.
- **Fixture isolation for `check_page.py`** (Question: How should synthetic fixtures supply custom `WORKFLOW.md` and `diagrams/` when `check_page.py` derives `REPO` from `__file__`?): Copied `maintainer/check_page.py` into `<TemporaryDirectory>/maintainer/check_page.py` and invoked it with `python3 -I`.
- **Check 9 line cap boundary** (Question: Does "under 120 lines" mean `< 120` or `<= 120`?): Strict `< 120` (119 passes, 120 fails), matching the prior `< 80` check.
- **Distinguishing new Check 5 failure from legacy ban** (Question: How should `<details>`-without-`<summary>` tests distinguish the new rule from the legacy `no details element` ban?): Asserted non-zero exit, absence of `FAIL  no details element`, and presence of `summary` in stdout.
- **Direct `<summary>` child for nested `<details>`** (Question: Should `<summary>` be required as a direct child of each `<details>`, including nested `<details>`?): Yes, tracked with an open non-void element stack in `Walker`.
- **Popover attribute forms** (Question: Should bare boolean `popover` as well as valued `popover="auto"`/`"manual"`/`"hint"`/`""` satisfy Check 5b?): Yes; any element with a non-empty `id` and `"popover" in attrs` counts as a valid popover target.
- **Scoping Check 10 to `WORKFLOW.md` figures** (Question: Should Check 10 extract diagram stems outside fenced code blocks in `WORKFLOW.md` and flag any inline SVG not referenced in `WORKFLOW.md`?): Yes, keeping strict 1:1 parity for `WORKFLOW.md` figures while allowing standalone SVGs such as `diagrams/the-path-overview.svg`.

### S2
- **Measuring rendered height of `diagrams/the-path-overview.svg`** (Question: How should "rendered height is at most 300px" be measured?): Required explicit numeric `width` and `height` attributes alongside `viewBox`, asserting `width > height > 0` for both and rendered `height <= 300`.
- **Matching five step labels in SVG** (Question: How should the five step labels be matched if a label wraps across `<tspan>` or adjacent `<text>` elements?): Joined `<text>` content in document order with collapsed whitespace and asserted all five exact labels appear in order.
- **Overview SVG token subset** (Question: Must `diagrams/the-path-overview.svg` define all seven colour tokens even if `--owner-tint` is unused?): Required the five core tokens (`--bg`, `--surface`, `--ink`, `--ink-soft`, `--muted`) in light and dark `:root`, exact palette matches for any defined token, and no hardcoded colours outside the two token blocks.
- **Overview SVG canvas dimensions** (Question: Should `diagrams/the-path-overview.svg` use `880x200` instead of `840x200`?): Used `880x200` (`height=200 <= 300`, `width > height`) so all five `152px` step cards comfortably hold `AGENT` and `OWNER` chips side by side.
- **`diagrams/the-path.svg` shortening threshold** (Question: What height reduction should be asserted on `diagrams/the-path.svg` from its 900px baseline?): Asserted rendered `height < 900` (shortened from `viewBox="0 0 336 720" height="900"` to `viewBox="0 0 336 624" height="780"`).
- **Unmodified vertical diagrams** (Question: Should `diagrams/owner-decision.svg` and `diagrams/track-question.svg` be modified?): Left unchanged because they are already compact (`408` and `520` viewBox height) with concise labels and no redundant legend.
- **Legend removal in slice diagrams** (Question: Should the redundant bottom legend be removed from both `per-slice.svg` and `slice-without-specs.svg`?): Removed from both (shortening both from `568` to `456` viewBox height) so all seven vertical diagrams follow the same legend-free convention and the two slice diagrams stay vertically aligned.

### S3
- **Overview-to-setup boundary in `README.md`** (Question: How should tests locate the boundary between overview and setup without coupling to one heading title?): Located setup start at the earliest setup/install heading, `**Start a new project.**`, or core install/init command.
- **Parsing `<details>` in Markdown** (Question: How should tests ignore inline-code mentions like `` `<details>` `` in `## Edit this repo`?): Masked fenced code blocks and inline code spans before parsing `<details>`/`<summary>` tags with `HTMLParser`.
- **Harness setup guard markers** (Question: What confirms `README.md` preserves install, repo setup, and update for Claude Code and `agy`?): Checked eight concrete command/config markers for both harnesses in the setup region below the overview.
- **`## Edit this repo` update criteria** (Question: How should tests verify the interactive page rules without brittle phrasing?): Asserted mention of `<details>`/collapsible disclosure and `popover`/tooltip controls alongside the `4,900`-word and works-without-script rules.
- **Placement of status, glossary, and repo file table** (Question: Should status, glossary, and the file table stay at the top of `README.md` or fold into a secondary `<details>` block?): Folded into a `<details><summary>Status, glossary and repo files</summary>` block under `## The plugin` so the opening stays concise before `## Set up`.
- **Section ordering under `## Set up`** (Question: Should plugin install come before repo setup or after it?): Ordered `### Install the plugin`, `### Set up a repo`, `### Name the plugin in a repo`, and `### Update the plugin` linearly under `## Set up`.

### S4
- **Chapter 2 summary table check** (Question: How should tests verify replacement of the six-field prose header without coupling to column names?): Checked each of the five chapter 2 step openings for a GFM pipe table (`>= 2` data rows) and absence of legacy `**Goes in:**`, `**Who acts:**`, `**Checks:**`, `**Comes out:**` prose headers.
- **GitHub alert migration for `Example:` callouts** (Question: How should `> **Example:**` callouts be styled?): Tests required `Note:`, `Optional:`, `Owner:`, `Open:`, and `Status:` to migrate to GitHub alerts (`> [!NOTE]` / `> [!IMPORTANT]`), allowing `Example:` as plain blockquote or alert; the code writer styled all `Example:` callouts as `> [!NOTE]` with fenced blocks inside `> ` so example headings are not parsed as document headings.
- **Skill link count threshold** (Question: What proves `WORKFLOW.md` expanded its relative links to `skills/` beyond the baseline of 2 files?): Asserted at least 4 distinct files across at least 3 skill directories (code writer linked 24 distinct files across `skills/`).
- **Word count measurement** (Question: How is the 19,166-word baseline measured?): Whitespace tokenization via `len(text.split())`, strictly `< 19166` (reduced from 19,166 to 12,810 words).
- **Heading anchor and caption preservation** (Question: Does `maintainer/check_page.py` already verify all 57 heading anchors and 7 `*Figure:*` captions?): Yes, via Checks 2, 4, and 10b.
- **Link target for `skills/pr/SKILL.md`** (Question: Should `WORKFLOW.md` link to `skills/pr/SKILL.md#merge` or `skills/pr/SKILL.md`?): Linked to `skills/pr/SKILL.md` without `#merge` because `maintainer/check_tree.py`'s `Doc.fenced()` mis-tracks nested 4-backtick fences in `skills/pr/SKILL.md` lines 90-97.

### S5
- **Minimum popover tooltip count** (Question: How many inline term/rule popovers should exist when no numeric floor is specified?): Asserted at least 3 `<button popovertarget>` triggers resolving to at least 3 distinct `popover` elements with non-empty text, including at least 1 in Flow view (code writer added 8 popovers with 13 Flow triggers and 8 hide buttons).
- **Minimum callout and stop-bar `<details>` count** (Question: How many callout and stop-bar `<details>` blocks must exist on the Flow spine?): Asserted at least 3 collapsed callout `<details>` blocks in Flow view (with no `.openl` unfolded outside `<details>`) and at least 3 Flow steps folding exception-stop bars into collapsed `<details>` blocks (code writer folded 25 callouts/stops across all 5 steps).
- **Interactive elements beside SVGs in branch cards** (Question: Must `#a-disputed-test` and `#the-fix-round` each hold both a popover and a nested `<details>`, or at least one?): Asserted each holds its synced inline `<svg>` outside `<summary>` plus at least one popover trigger or nested `<details>` (code writer included both).
- **Placement of `[popover]` elements in the DOM** (Question: Where should the `[popover]` elements live so view switching never hides them?): Placed all 8 `<div id="tip-..." class="tip" popover>` elements in a `<div class="tips">` container at the end of `<main>` without `data-view`.
- **`Expand all / Collapse all` scoping and no-JS fallback** (Question: How should the toggle behave across views and without JS?): Scoped the `.bar .views` toggle to `<details>` in the active view, hid it in markup (`hidden`) when JS is disabled, and hid it on views with zero `<details>`.
- **Theme-safe shadow token** (Question: How should `[popover].tip` apply elevation without violating Check 6's token-only colour rule?): Added `--shadow` inside all three theme token blocks (`:root`, `@media (prefers-color-scheme: dark)` `:root:not([data-theme="light"])`, and `:root[data-theme="dark"]`).
- **Print expansion of collapsed `<details>`** (Question: How should print CSS preserve readability for collapsed `<details>`?): Added `details::details-content { content-visibility: visible; display: block; }` in `@media print` alongside hiding `.toggle-all`/`.tip-close` and preventing mid-card splits on `details.if`.
- **Static verification of inline `<script>` behavior** (Question: How to test JS behavior within Python stdlib `unittest`?): Checked non-comment `<script>` source for `Expand all` / `Collapse all`, `<details>` `.open` toggling, `hashchange`/`location.hash`, and ancestor `details` traversal (`closest`/`parentElement`/`parentNode`).

## Bugs fixed, fix slices, and leads

- **Bugs fixed:** none.
- **Fix slices:** none.
- **Leads (pre-existing code outside this change):**
  - `maintainer/check_tree.py` (`Doc.fenced()`): only tracks 3-backtick fence markers, so nested 4-backtick fences in `skills/pr/SKILL.md` (lines 90-97) cause line 99 (`## Merge`) to be treated as fenced, causing Check c to reject links to `skills/pr/SKILL.md#merge`.

## Disputed tests

- **S4:** `maintainer/test_workflow_md.py` (`TestWorkflowMdStructure.test_chapter_two_steps_present_happy_path_before_stops_and_notes`)
  - **Cause:** Eagerly evaluated `misplaced_happy_path.group(0)` inside the message argument to `self.assertIsNone(...)`, raising `AttributeError: 'NoneType' object has no attribute 'group'` on any compliant `WORKFLOW.md` whose Chapter 2 step intro contained stops or alert callouts without misplaced happy-path content.
  - **Ruling:** By the spec (`openspec/changes/simplify-workflow-docs/specs/workflow-docs/spec.md`, `Pure-Markdown happy-path-first WORKFLOW.md`) in favor of the code writer.
  - **Correction commit:** `9a26df4` `test(workflow-md): guard happy-path assertion message against None` (`Tests-For: S4`).

## Guard tests

### S1 (`maintainer/test_check_page.py`)
- `TestCheckPageDiagramParity.test_out_of_sync_workflow_inline_svg_fails_check_10`: guards `Out-of-sync WORKFLOW.md inline SVG fails Check 10`.
- `TestCheckPageScriptCapAndGuardrails.test_script_at_120_lines_fails`: guards Check 9's `< 120` script line cap (Done when).
- `TestCheckPageScriptCapAndGuardrails.test_word_limit_over_4900_fails`: guards the 4,900-word limit outside SVG (Done when).
- `TestCheckPageScriptCapAndGuardrails.test_colour_outside_token_blocks_fails`: guards token-only colour checking (Done when).
- `TestCheckPageScriptCapAndGuardrails.test_em_dash_fails`: guards the no-dash check (Done when).
- `TestCheckPageScriptCapAndGuardrails.test_private_word_leak_fails`: guards the no-private-word leak check (Done when).
- `TestCheckPageScriptCapAndGuardrails.test_script_network_call_fails`: guards the no-network script ban (Done when).
- `TestCheckPageScriptCapAndGuardrails.test_script_storage_call_fails`: guards the no-storage script ban (Done when).
- `TestRealRepoAndMaintainerReadme.test_real_repo_workflow_html_passes_check_page`: guards `maintainer/check_page.py` passing on the real repo tree (Seam).

### S2 (`maintainer/test_diagrams.py`)
- `TestDiagramGuards.test_guard_all_diagrams_valid_xml_with_token_only_colours`: guards `Overview SVG has compact horizontal geometry and valid tokens` and `Simplified branch SVGs are shorter and synced with workflow.html` (XML validity and token-only colours across `diagrams/*.svg`).
- `TestDiagramGuards.test_guard_check_page_passes_with_synced_inline_figures`: guards `Simplified branch SVGs are shorter and synced with workflow.html` (`check_page.py` Check 10).
- `TestDiagramGuards.test_guard_check_tree_passes`: guards S2 Done when (`check_tree.py` passes).

### S3 (`maintainer/test_readme.py`)
- `TestReadmeGuards.test_guard_setup_keeps_install_repo_setup_and_update_for_both_harnesses`: guards `harness-support/spec.md` and S3 Done when (Claude Code and `agy` install, repo setup, and update remain below the overview).
- `TestReadmeGuards.test_guard_check_tree_passes`: guards `New reader sees the overview before setup in README.md` (`check_tree.py` passes).

### S4 (`maintainer/test_workflow_md.py`)
- `TestWorkflowMdGuards.test_guard_no_details_tags_in_workflow_md`: guards `WORKFLOW.md is pure Markdown with summary tables and GitHub alerts` (zero `<details>` tags).
- `TestWorkflowMdGuards.test_guard_check_tree_passes`: guards both S4 scenarios (`check_tree.py`, including Check c relative link resolution).
- `TestWorkflowMdGuards.test_guard_check_page_passes_preserving_anchors_and_captions`: guards S4 Done when (existing heading anchors and `*Figure:*` captions preserved in `check_page.py`).

### S5 (`maintainer/test_workflow_html.py`)
- `TestWorkflowHtmlGuards.test_guard_happy_path_remains_visible_at_rest_outside_details`: guards `workflow.html uses native popovers and collapsible details and passes checks` (Flow spine happy path stays visible at rest outside `<details>`).
- `TestWorkflowHtmlGuards.test_guard_check_page_passes_all_checks`: guards both S5 scenarios (`check_page.py` passes every check, staying under 4,900 words outside SVG).
- `TestWorkflowHtmlGuards.test_guard_check_tree_passes`: guards S5 Done when (`check_tree.py` passes).

## Base failures and checkout failures

- Before S1 started, `python3 -m unittest` exited with code 5 (`NO TESTS RAN`) on `main` (`28794b6`) because no Python test files existed on `main` yet (resolved by S1 adding the test suite; owner selected `python3 -m unittest` in Q1 with this baseline behavior noted).
- No base failures on existing tests or checks, no checkout failures, and no changed command forms.

## Failed checks

- No red-check, test-lock, full-test, or check-command failures at commits.
- During S4 round 1, `python3 -m unittest` raised `AttributeError` in `test_chapter_two_steps_present_happy_path_before_stops_and_notes` (see Disputed tests above). `WORKFLOW.md` was stashed (`set aside: S4`), the disputed test was corrected and committed at `9a26df4`, `WORKFLOW.md` was popped back from stash, and a fresh S4 code writer verified all 41 tests green.

## Stops of the build

- **Before S1 (Q1):** `openspec/config.yaml` did not set a `Tests:` command. Owner answered **A**: `python3 -m unittest`.
- Note on Fresh base check: `NO FETCH: the remote was not read` (local `main` matched `origin/main` at `28794b6`).

## Fix round

Base: main
Project rules: defaults
Check command: none

### Findings, routes and outcomes
- **Hard finding (`workflow.html:2157`, `#tip-ledger` JSONL vs YAML, citing `README.md:346` and `WORKFLOW.md:292`):** Route: `Fix`. Outcome: fixed in `c6e57bf` by a fresh code writer (`One YAML file (questions.yaml) recording every question, option, prediction, answer and agent choice from explore and propose.`). Code writer also audited the full `main...HEAD` diff (`git grep -in jsonl`, all 8 popovers, all 4 stop-count `<summary>` labels, and all SVG `<text>` changes) and found no other contradiction with `WORKFLOW.md`. Test lock against `99c6080` passed; `python3 -m unittest` passed (52 tests in 2.614s).
- **Past commit finding (`4f18d27`, `docs(workflow): restructure steps with tables, alerts and skill links`, citing `README.md:335-337`):** Route: `Past commit`. Outcome: owner answered **A** (`Keep it as it is`); closed by the `past` record below.
- **Past commit finding (`eaf5b5c`, `feat(workflow-html): add native popovers and collapsible details`, citing `README.md:335-337`):** Route: `Past commit`. Outcome: owner answered **A** (`Keep it as it is`); closed by the `past` record below.

### Commits
- `c6e57bf` `fix(workflow-html): align ledger popover with questions.yaml`

### Questions put to the owner
- **Step 4 Q1 (test command):** `openspec/config.yaml` had no `Tests:` line. Owner answered **A** (`python3 -m unittest`).
- **Fix round Q1 (`4f18d27`):** `WORKFLOW.md` committed without `workflow.html` (`README.md:335-337`). Owner answered **A** (`Keep it as it is`).
- **Fix round Q2 (`eaf5b5c`):** `workflow.html` committed without `WORKFLOW.md` (`README.md:335-337`). Owner answered **A** (`Keep it as it is`).

### Code writer assumptions
- Included `(<code>questions.yaml</code>)` and `answer and agent choice from explore and propose` in `#tip-ledger` to match `WORKFLOW.md:292` and existing popover formatting while keeping word count under 4,900 (`4,860 of 4,900`).
- Left `#tip-base-failure` (`workflow.html:2173`) unchanged as a non-blocking lead matching pre-existing `workflow.html:1495`.

### Disputed tests, bugs fixed and bugs left
- Disputed tests: none.
- Bugs fixed: none.
- Bugs left: none.

### Leads
- `workflow.html:2173` (`#tip-base-failure`, judgement call): mirrors pre-existing `workflow.html:1495`, omitting build baseline/runs, check commands, and the third option (`run an approved alternate form`) in `WORKFLOW.md:645-647`.
- `maintainer/README.md:21` (suggestion): names only `test_check_page.py`, omitting `test_diagrams.py`, `test_readme.py`, `test_workflow_md.py`, and `test_workflow_html.py`.
- Possible Duplicated Code (`maintainer/test_readme.py:29-103`, `maintainer/test_workflow_md.py:49-110`): repeated fence-tracking loops and link regex/helper definitions.
- Possible Duplicated Code (`maintainer/check_page.py:31-34`, `maintainer/test_workflow_html.py:19-34`): duplicate 14-tag `VOID` / `VOID_TAGS` set.
- Possible Duplicated Code (`maintainer/test_workflow_html.py:149-171`): `DomBuilder.handle_starttag` and `handle_startendtag` duplicate `Node(...)` construction and `by_id` registration.
- Possible Duplicated Code (`maintainer/check_page.py:148-157`): `workflow_figures` repeats `line.startswith("\`\`\`")` fence toggling from `headings` (`:127-134`).
- Possible Duplicated Code (`maintainer/test_*.py`): repeated `subprocess.run` invocations of `check_page.py` and `check_tree.py` across the five test modules.
- Possible Duplicated Code (`workflow.html:544-583`): `details.if > summary.if-head` and `details.fold > summary` repeat triangle-marker CSS.

### Answers
- Answer: past | 4f18d2725d884c45d47c515226c508eea54d6325 | keep | WORKFLOW.md committed without workflow.html (README.md Edit this repo) | 2026-12-04T13:28Z
- Answer: past | eaf5b5cccc4e8ae1ab7a5ea34d7d391e137aa7c8 | keep | workflow.html committed without WORKFLOW.md (README.md Edit this repo) | 2026-12-04T13:28Z

## Fix round (result gate)

Base: main
Project rules: defaults
Check command: none

### Findings, routes and outcomes
- **Result-gate owner comment (`diagrams/the-path-overview.svg`):** *"Wait, I thought I as the owner is part of propose as well because I am reviewing the change."* Route: `Owner` -> `Fix` (owner chose **B with "Solid vs dashed OWNER chip"**). Outcome: fixed in `4823d3c` by a fresh code writer across `diagrams/the-path-overview.svg` (`880x240`), `diagrams/the-path.svg` (`336x680` / `420x850`), `WORKFLOW.md` (`Who does what` + Step 2/3/4 `Who acts`), `workflow.html` (`.d-chip-owner-opt` + `.hchip.owner-opt`, synced inline `the-path.svg`, `#step-3-build`, `#p-who`; `4,878 of 4,900` words outside SVG), and `README.md` (caption, core-rules conditional gate wording, glossary), all committed together (`README.md:335-337`). Test lock against `8177bda` passed; `python3 -m unittest` passed (52 tests in 2.847s).

### Commits
- `4823d3c` `docs(workflow-docs): show solid and dashed owner chips`

### Questions put to the owner
- **Result gate Q1 (owner role on Propose and Verify):** Owner answered **B with "Solid vs dashed OWNER chip"** (solid filled plum `OWNER` for routine steps `Explore` and `Pull request and archive`; hollow dashed plum `OWNER` for conditional gate/start/stop steps `Propose`, `Build`, and `Verify`).

### Code writer assumptions
- Added inline chip keys inside both `diagrams/the-path-overview.svg` (`880x240`, `<= 300px`) and `diagrams/the-path.svg` (`336x680`, rendered `420x850`, `< 900px`), plus a 1-sentence italic note in `README.md`.
- Added one matching sentence in `WORKFLOW.md` `Who does what` so `#p-who` in `workflow.html` states nothing absent from `WORKFLOW.md`.
- Updated the `*owner gate*` glossary line in `README.md` (`when its criteria trigger`) and `#step-3-build` (`unless stopped`) in `workflow.html` for consistency.
- Left `Side step` in `diagrams/the-path.svg` as `AGENT`-only.

### Disputed tests, bugs fixed and bugs left
- Disputed tests: none.
- Bugs fixed: none.
- Bugs left: none.

### Leads
- Unchanged from Pass 2 verify report (non-blocking).

### Answers
- None new in this round (earlier `past` records above remain in effect).
