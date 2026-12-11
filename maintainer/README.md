# Maintainer scripts

Two scripts check this repo and write nothing. A third, `build_site.py`, builds the public site
and writes only into the folder you give it. Run them from the repo root.

- `check_tree.py` checks the plugin tree: the fixed phrases of the skills, the names and
  branches in them, the links, and the leak grep.
  Check 1 also keeps the list of the old places in one home: under `skills/`, only
  `skills/setup/CONVERT.md` holds an item of that list (a rules section of the six, the
  `Rules file:` line, a command line or a gate line), and each item stands there after the
  heading `## What an old place is`. Each of the three step commands and of the four skills that
  read a rule of the project looks for an old place and points at that section.
  Check b reads the three JSON manifests: each `plugin.json` holds a `version`, and
  `.antigravity-plugin/plugin.json` equals `.claude-plugin/plugin.json` in every field the two
  share. The `version` is
  `MAJOR.MINOR.PATCH` with no leading zero, no pre-release part, no build part and no `v`
  prefix, such as `0.2.0`; check b names the file, the line and the value of a version that
  is not. Check d runs `agy plugin validate --strict` on the tree, and prints SKIP when `agy`
  is not on the PATH. When the environment variable `CI` is set, a missing `agy` fails
  check d, so a CI job cannot pass without it. Check d accepts one warning: that the root
  `AGENTS.md` is never loaded as a plugin rule, because that file is the repo guide.
  The leak checks 9 and a accept one address, `noreply@anthropic.com`, of the attribution
  line in `AGENTS.md`.
  Check e finds a line of `skills/` that names a tool of one harness and not the matching
  tool of the other.
  Check f reads the reference documents of `docs/reference/`: the list under
  `## The phases and their stages` in `docs/reference/README.md` names the four phases and their
  23 stages in the order of the stage table of the script, no document holds a `<details>`
  element, each blockquote is a GitHub alert (`> [!NOTE]` or `> [!IMPORTANT]`). Check f also reads the form of each phase
  document that exists (`idea.md`, `build.md`, `verify.md`,
  `ship.md`): before its first stage section, one stage list (a numbered
  list with one link per stage section, in order, each with the text `Stage <n>: <name>` and the
  heading of that section as its target) and a link to `README.md#the-phases-and-their-stages`;
  its headings `## Stage <n>: <name>` in the order of the stage table, in each stage a frame
  table with the rows `Runs`, `Goes in`, `Who acts`, `Checks`, `Comes out` and
  `Stops for the owner` in that order, and a numbered list of steps; a `Runs` row that starts
  with `Only when` and a condition for `Trouble` and `Fix round`, and with `Always`
  for every other stage; and in the stage `Slices and tests` of `idea.md`, one
  note that starts with `**Open:**` and holds the words `test strategy document`; four stages of
  `idea.md` hold their words, whatever their case: `critical behaviour` in Product design, `seam map`
  in Architecture design, `interface sheet` in Program design and `seam map` in Slices and tests.
  Check f also requires the eight reference documents (`README.md`, the four phase documents,
  `other-roads.md`, `optional-parts.md` and `setup.md`), fails on a document of a retired phase (`explore.md`, `propose.md`,
  `pull-request-and-archive.md`), fails on the file of the old one-file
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
  Check c checks the relative links of every `.md` file of `docs/reference/`, every `.md` file
  under `skills/`, `README.md` and `profiles/TEMPLATE.md`, and their links that start with the
  `repository` address of `.claude-plugin/plugin.json` and `/blob/main/` (links into this repo's
  main branch): the path must be a file or folder of the tree, and an anchor a heading of the
  file. A failure names the file, the line and the link.
  Check g fails on a line of `README.md`, `profiles/TEMPLATE.md`, `workflow.html`, a document of
  `docs/reference/` or a file of `diagrams/` that calls a phase a step: `five steps`,
  `five-step`, `five workflow steps`, `four steps`, `four-step` (each also with a capital first
  letter), or `Step <n>:` with a number from 1 to 5. It matches whole
  words, so `step command`, `side step` and the page id
  `2-the-path-five-steps-from-an-idea-to-main` pass.
  Check h compares the current version of the setup skill in four places:
  `CURRENT_VERSION` in `skills/setup/check_config.py`, the last step of `STEPS` in
  `skills/setup/migrate_config.py`, the last heading `## Version <n>` of `skills/setup/MIGRATE.md`
  and the first line `version: <n>` of `examples/i2c.yaml`. It names each file that differs from the
  check script.
  Check i fails on a file of the kit that names a key or a block of the old form of `i2c.yaml`.
  It reads `skills/`, `docs/reference/`, `examples/`, `profiles/`, `README.md` and `workflow.html`,
  and leaves out the migration guide and the migration program.
  The test `test_setup_version.py` keeps a stored record of the current version under
  `maintainer/fixtures/setup-version/<n>/`: the keys that the check script accepts, and the SHA-256
  of each example file that setup copies into a repo (`examples/openspec-config.yaml` and
  `examples/verify.md`). The test fails when a key or one of those files differs from the record,
  and its message names what the change owes: a new version, a step of the migration program and a
  section of the migration guide. `test_migrate_config.py` runs each step of the program on an old
  example file: a file from before the version for the step to version 1, and a file of version 1
  for the step to version 2. `test_migrate_guide.py` reads the guide.
  Run `python3 -I -B maintainer/check_tree.py`. Add `--tree DIR` to check another copy.
- `check_page.py` checks the form of `workflow.html`, the walkthrough of one change. The
  screens `start`, `idea`, `build`, `verify`, `ship` and
  `try-it` stand once each, in this order, as `<section data-screen id="...">`. The closing
  screen `try-it` links to `README.md` and to `docs/reference/README.md`. Each phase screen
  holds one panel (`<ol data-panel>`) with steps `<li data-step id="<phase>-<n>">`, `n` from 1
  without a gap, each with text; one owner note (`data-owner`); one What if
  (`<details data-what-if>` with a `<summary>`); and one loop diagram (`<details data-loop>`
  with a `<summary>` and one `<svg>`). The script finds these parts by data attributes, not by
  class names.
  It also keeps the guardrails: a word limit (under 2,500 outside SVG), no id twice, every
  `href="#..."` resolves, every `<details>` holds a `<summary>` child, every `popovertarget`
  names an existing element `id` with a `popover` attribute, token-only colours, no dashes, no
  private words, no version numbers, and the page frame (including one inline `<script>` under
  120 lines with no network or storage calls). Each relative link of the page must name a file
  of the tree. The script reads no file of `docs/reference/` or `diagrams/`: the page may
  simplify the reference, and review checks that it does not contradict it.
  `maintainer/designs/workflow-md-anchors.md` maps each anchor of the old one-file flow to the
  document and anchor that hold its text now.
  Run `python3 -I maintainer/check_page.py`. An optional path argument names another page.
- `build_site.py` builds the public site: each reader document as a page, with the walkthrough
  as `index.html`. Run `python3 maintainer/build_site.py --out DIR`. It needs the two packages
  of `maintainer/requirements-site.txt`, `markdown-it-py` and `mdurl`, each pinned by version and
  SHA-256. Install them in a venv, so pip stays out of the system site:
  Put the venv outside the repo, because `check_tree.py` walks every file under the repo root:
  `python3 -m venv --system-site-packages ~/.cache/i2c-site-venv` (the unit tests also need PyYAML,
  which the venv then takes from the system site), then
  `~/.cache/i2c-site-venv/bin/python -m pip install --require-hashes -r maintainer/requirements-site.txt`,
  then run the build and the unit tests with `~/.cache/i2c-site-venv/bin/python`. Without the packages, the build
  and its tests print one SKIP line and pass. When the environment variable `CI` is set, a
  missing package fails them. CI installs the packages the same way and builds into a temp
  folder; `.github/workflows/pages.yml` builds into `_site` and deploys it on a push to `main`.
- `test_check_page.py` tests `check_page.py` against synthetic fixture pages and the real repo.
  Run `python3 -m unittest` from the repo root.

An optional file, `maintainer/private-words.txt`, adds a maintainer's own search words to the
leak checks. Git ignores it. Each line is `<label>`, a tab, then `<regex>`. A line that starts
with `#` is a comment. Without the file, both scripts say so in one line and run the generic checks.
