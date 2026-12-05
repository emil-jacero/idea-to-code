# Maintainer scripts

Two scripts check this repo. They read and never write. Run them from the repo root.

- `check_tree.py` checks the plugin tree: the fixed phrases of the skills, the names and
  branches in them, the links, and the leak grep.
  Check 1 also keeps the list of the old places in one home: under `skills/`, only
  `skills/setup/CONVERT.md` holds an item of that list (a rules section of the six, the
  `Rules file:` line, a command line or a gate line), and each item stands there after the
  heading `## What an old place is`. Each of the four step commands and of the four skills that
  read a rule of the project looks for an old place and points at that section.
  Check b reads the three JSON manifests: each `plugin.json` holds a `version`, and
  `.antigravity-plugin/plugin.json` equals `.claude-plugin/plugin.json` in every field the two
  share. Check d runs
  `agy plugin validate --strict` on the tree, and prints SKIP when `agy` is not on the PATH.
  Check e finds a line of `skills/` that names a tool of one harness and not the matching
  tool of the other.
  Check f reads the reference documents of `docs/reference/`: the list under
  `## The phases and their stages` in `docs/reference/README.md` names the five phases and their
  26 stages in the order of the stage table of the script, no document holds a `<details>`
  element, each blockquote is a GitHub alert (`> [!NOTE]` or `> [!IMPORTANT]`), and the
  documents hold fewer than 19,166 words together. Check f also reads the form of each phase
  document that exists (`explore.md`, `propose.md`, `build.md`, `verify.md`,
  `pull-request-and-archive.md`): before its first stage section, one stage list (a numbered
  list with one link per stage section, in order, each with the text `Stage <n>: <name>` and the
  heading of that section as its target) and a link to `README.md#the-phases-and-their-stages`;
  its headings `## Stage <n>: <name>` in the order of the stage table, in each stage a frame
  table with the rows `Runs`, `Goes in`, `Who acts`, `Checks`, `Comes out` and
  `Stops for the owner` in that order, and a numbered list of steps; a `Runs` row that starts
  with `Only when` and a condition for `Side work`, `Trouble` and `Fix round`, and with `Always`
  for every other stage; and in the stage `Test design` of `explore.md` and of `propose.md`, one
  note that starts with `**Open:**` and holds the words `test strategy`.
  Check f also requires the nine reference documents (`README.md`, the five phase documents,
  `other-roads.md`, `optional-parts.md` and `setup.md`), fails on the file of the old one-file
  flow at the root, and fails on a line of a file outside `openspec/` that names that file.
  Check 8 requires the fixed phrase on routing commands in `docs/reference/optional-parts.md`
  and the other five in `docs/reference/setup.md`, and a link from the reference documents to
  `examples/project-rules.md`, `examples/verify.md` and `profiles/TEMPLATE.md`.
  Check 8 also requires the name `i2c.yaml` in `docs/reference/setup.md`, in `README.md` and in
  `profiles/TEMPLATE.md`. In the section `## Many repos in one workspace` of
  `docs/reference/optional-parts.md`, it requires the two fixed phrases on the workspace block:
  the section names the `workspace` block, and it says that the `i2c.yaml` of each repo stays
  complete. In the config example, `examples/openspec-config.yaml`, it requires the names
  `idea-to-code:slice-build` and `idea-to-code:owner-gate`, and no longer a command line or a
  gate line: `test_openspec_config_example.py` fails when one stands there.
  Check c checks the relative links of every `.md` file of `docs/reference/`, `README.md` and
  `profiles/TEMPLATE.md`, and their links that start with the `repository` address of
  `.claude-plugin/plugin.json` and `/blob/main/` (links into this repo's main branch): the path
  must be a file or folder of the tree, and an anchor a heading of the file.
  Check g fails on a line of `README.md`, `profiles/TEMPLATE.md`, `workflow.html`, a document of
  `docs/reference/` or a file of `diagrams/` that calls a phase a step: `five steps`,
  `five-step`, `five workflow steps`, or `Step <n>:` with a number from 1 to 5. It matches whole
  words, so `step command`, `side step` and the page id
  `2-the-path-five-steps-from-an-idea-to-main` pass.
  Run `python3 -I -B maintainer/check_tree.py`. Add `--tree DIR` to check another copy.
- `check_page.py` checks `workflow.html` against every `.md` file of `docs/reference/` and
  `diagrams/`: word limit (4,900 outside SVG), pointers, ids and links, `<details>` elements
  (every `<details>` must hold a `<summary>` child) and `popovertarget` references (each must
  resolve to an existing element `id` with a `popover` attribute), token-only colours, dashes,
  private words, the page frame (including one inline `<script>` under 120 lines with no network
  or storage calls), inline figures and captions.
  Each pointer of a `data-src` has the form `<document>#<anchor>`: the file name of a reference
  document without `.md`, and the anchor of a heading in it (`build#stage-3-tests-first`). A
  pointer without a document, a pointer to a missing document and a pointer to a missing heading
  fail, and so does a reference document that no pointer names. No id may stand twice, and every
  `href="#..."` must resolve. The inline figures are the diagrams that the reference documents
  link as `../../diagrams/<name>.svg`: each stands once in the page and equals its file (with
  `<style>` removed), and a standalone SVG such as `diagrams/the-path-overview.svg` is allowed.
  Each `figcaption` equals the `*Figure:*` caption of its figure in the reference documents,
  word for word. `maintainer/designs/workflow-md-anchors.md` maps each anchor of the old
  one-file flow to the document and anchor that hold its text now.
  Run `python3 -I maintainer/check_page.py`. An optional path argument names another page.
- `test_check_page.py` tests `check_page.py` against synthetic fixture pages and the real repo.
  Run `python3 -m unittest` from the repo root.

An optional file, `maintainer/private-words.txt`, adds a maintainer's own search words to the
leak checks. Git ignores it. Each line is `<label>`, a tab, then `<regex>`. A line that starts
with `#` is a comment. Without the file, both scripts say so in one line and run the generic checks.
