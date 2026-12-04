# Maintainer scripts

Two scripts check this repo. They read and never write. Run them from the repo root.

- `check_tree.py` checks the plugin tree: the fixed phrases of the skills, the names and
  branches in them, the links, and the leak grep. Check b reads the three JSON manifests: each
  `plugin.json` holds a `version`, and `.antigravity-plugin/plugin.json` equals
  `.claude-plugin/plugin.json` in every field the two share. Check d runs
  `agy plugin validate --strict` on the tree, and prints SKIP when `agy` is not on the PATH.
  Check e finds a line of `skills/` that names a tool of one harness and not the matching
  tool of the other.
  Check f reads the reference documents of `docs/reference/`: the list under
  `## The phases and their stages` in `docs/reference/README.md` names the five phases and their
  26 stages in the order of the stage table of the script, no document holds a `<details>`
  element, each blockquote is a GitHub alert (`> [!NOTE]` or `> [!IMPORTANT]`), and the
  documents hold fewer than 19,166 words together. Check c checks the relative links of every
  `.md` file of `docs/reference/`, with those of `WORKFLOW.md`, `README.md` and
  `profiles/TEMPLATE.md`.
  Run `python3 -I -B maintainer/check_tree.py`. Add `--tree DIR` to check another copy.
- `check_page.py` checks `workflow.html` against `WORKFLOW.md` and `diagrams/`: word limit
  (4,900 outside SVG), anchors and links, `<details>` elements (every `<details>` must hold a
  `<summary>` child) and `popovertarget` references (each must resolve to an existing element
  `id` with a `popover` attribute), token-only colours, dashes, private words, the page frame
  (including one inline `<script>` under 120 lines with no network or storage calls), inline
  figures scoped to diagrams referenced in `WORKFLOW.md` (allowing standalone SVGs such as
  `diagrams/the-path-overview.svg`), and captions.
  Run `python3 -I maintainer/check_page.py`. An optional path argument names another page.
- `test_check_page.py` tests `check_page.py` against synthetic fixture pages and the real repo.
  Run `python3 -m unittest` from the repo root.

An optional file, `maintainer/private-words.txt`, adds a maintainer's own search words to the
leak checks. Git ignores it. Each line is `<label>`, a tab, then `<regex>`. A line that starts
with `#` is a comment. Without the file, both scripts say so in one line and run the generic checks.
