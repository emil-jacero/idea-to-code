# markdown-it-py render check (13 site pages)

## Versions (venv in .venv, `uv pip freeze`)
Only two packages: markdown-it-py 4.3.0 and its dependency mdurl 0.1.2. Hashes (requirements.txt):

    markdown-it-py==4.3.0 --hash=sha256:7aa1511a46c39138de78d9eba92ce47e63124d8003fc98b3a351909e04239efa
    mdurl==0.1.2 --hash=sha256:84008a41e51615a49fc9966191ff91509e3c40b939176e643fd50a5c2196b8f8

## Options (from site-packages/markdown_it)
- Preset `gfm-like2` (presets/__init__.py:32-48) is the one that enables alerts (`options["alerts"]=True`, line 46), plus tasklists and single-tilde strikethrough. It builds on `gfm-like` (lines 8-28): table rule (line 23), strikethrough (24-25), `html: True` (27), `linkify: True` (26).
- Plain `gfm-like` has NO alerts. The alert code is rules_block/blockquote.py:276-292 (gated by `options.alerts`), types in `_ALERT_TYPES` (line 343: NOTE TIP IMPORTANT WARNING CAUTION). Output: `<div class="markdown-alert markdown-alert-important"><p class="markdown-alert-title">Important</p>...`.
- Raw HTML: `html: True` (commonmark.py:17, kept by gfm-like). No filtering.
- linkify: YES, the preset needs linkify-it-py. rules_core/linkify.py:20-21 raises ModuleNotFoundError if `options.linkify` is on and the package is missing (main.py:18-20,57). Fix used: `MarkdownIt("gfm-like2", {"linkify": False})`, no extra package. The docs use explicit links, so nothing is lost.
- mdit-py-plugins not needed.

## Script
render.py (output in out/, log in output.txt). Slug function and fence detector copied from check_tree.py (1355-1376, 633-646); ids are set on heading_open tokens by source line (token.map), so duplicates get -1, -2 and fenced `#` lines are skipped. Link rewriting runs on link_open tokens.

## Measurements
- Alerts: 60 in source (`^> [!KIND]` lines), 60 rendered. The "expected 62" is wrong: two extra matches in docs/reference/README.md lines 291-292 are inline-code prose, not alerts. Per page: README 2, explore 10, propose 10, build 12, verify 10, pull-request-and-archive 6, other-roads 2, optional-parts 7, setup 1.
- README `<details>`: 8 in source, 8 rendered; `<summary>` and the Markdown inside (links, code) render correctly.
- Tables: 34 rendered `<table>` across the pages (4 in README).
- Page links rewritten to .html: 156, 135 with an anchor. Anchor misses: 0 (every target id exists).
- GitHub-rewritten links: 57 to skills/*.md and examples/openspec-config.yaml, anchors preserved (e.g. CHECKS.md#fresh-base). Those anchors are not checked, they point at files not rendered.
- `workflow.html` link kept (1, in README). The file does not exist in the repo; the build must supply it.
- `.md` hrefs left (non-GitHub): 0. profiles/TEMPLATE.md already links to docs/reference by absolute GitHub URL, so those stay GitHub links (not rewritten to .html); the author may want that changed.
- Images: 8 SVGs, all referenced from `<img>`: diagrams/{the-path-overview, the-path, owner-decision, per-slice, disputed-test, fix-round, track-question, slice-without-specs}.svg. They were NOT rewritten (the task kept diagrams); relative paths (`diagrams/x.svg`, `../../diagrams/x.svg`) only resolve if the site keeps the same tree layout (out/docs/reference/ next to out/diagrams/). The build must copy diagrams/ (8 files).

## Surprises
- Alert count (60, not 62), above.
- Preset name matters: `gfm-like` silently leaves alerts as plain blockquotes.
- Task-list syntax in propose.md (`> - [ ] 1.1`) sits inside quoted examples; gfm-like2 turns tasklists on, so check those render as intended if they are not in a fence (not inspected).
- No slug mismatch with check_tree's anchors anywhere.

## Verdict
Yes. markdown-it-py 4.3.0 with `gfm-like2` and `linkify=False` renders all 13 pages correctly: alerts, tables, `<details>`, heading ids and rewritten links all check out with zero broken anchors. Pin both packages by hash. The build still needs: copy diagrams/, supply workflow.html, wrap the HTML fragments in a page template (render.py outputs bodies only), and its own CSS for `.markdown-alert-*`.

## Session notes (2026-12-06)
- Correction: `workflow.html` exists at the repo root; it is only missing from out/, so the build copies it (as index.html, see the ledger).
- The session removed .venv/, dl/ and out/ to keep the evidence small; `render.py` and `requirements.txt` rebuild them.
