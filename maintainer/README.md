# Maintainer scripts

Two scripts check this repo and write nothing. `build_site.py` builds the public site and writes
only into the folder you give it. `run_tests.py` runs the test files. Run them from the repo root.

- `check_tree.py` checks the plugin tree. It runs eleven checks, each one for a tool, a link or a
  leak guard that relies on it, and it checks no wording: no fixed phrase, no retired string,
  no name, no dash and no form of a document.
  Without `--tree`, it reads the files that `git ls-files --cached --others --exclude-standard`
  lists: the files git would commit, and no file that git ignores. Add `--tree DIR` to read every
  file of another copy of the tree. The `maintainer/` folder, the `.git` folder and
  `.agents/skills/` are never part of the tree that is read.
  After the checks, it prints one size line for each `skills/<folder>/SKILL.md` whose body holds
  more than 20,000 characters: `NOTE  size     <path>  <count> characters, over 20000`. The body is
  the text after the closing line of the front matter (the whole file when it has none), counted in
  characters, not bytes. The line is a note and fails nothing: it changes no exit code and no count
  of the summary line.
  The checks it keeps, with the letters and numbers of the older list:
  - Check 8: what another file names exists: the headings of `skills/slice-build/SKILL.md` and
    `skills/pr/SKILL.md` that other files point at, `skills/slice-build/CHECKS.md`,
    `skills/slice-build/BEFORE-FIRST-SLICE.md`, `skills/slice-build/AFTER-LAST-SLICE.md`,
    `skills/codebase-design/DEEPENING.md` and the three files that the reference documents link to.
  - Check 9 and check a: the layout (no `PLUGIN.md`, no `commands/` folder, `profiles/` holds only
    `TEMPLATE.md`, `skills/` holds the skill folders) and the leak grep: a local path, an email
    address and the private words. Both accept one address, `noreply@anthropic.com`, of the
    attribution line in `AGENTS.md`.
  - Check 10: the step commands `build`, `idea`, `ship` and `verify` hold only their allowed files (`SKILL.md`; the folder of `idea` also `LEVELS.md`, `WRITE.md`,
    `SECTIONS.md` and `REFINE.md`; the folder of `ship` also `FAILURES.md`), with
    a front matter that holds `name`, `description` and `argument-hint`.
  - Check b: the three JSON manifests parse and hold the expected values. Each `plugin.json` holds
    a `version` of the form `MAJOR.MINOR.PATCH`, such as `0.2.0`, and
    `.antigravity-plugin/plugin.json` equals `.claude-plugin/plugin.json` in every field the two
    share.
  - Check c: the relative links of `README.md`, `profiles/TEMPLATE.md`, every `.md` file of
    `docs/reference/` and every `.md` file under `skills/` resolve to a file or folder of the tree,
    and each anchor is a heading of the file. So do their links that start with the `repository`
    address of `.claude-plugin/plugin.json` and `/blob/main/`.
  - Check d: `agy plugin validate --strict` reports no error and no warning on the tree, except
    that the root `AGENTS.md` is never loaded as a plugin rule. It prints SKIP when `agy` is not
    on the PATH. When the environment variable `CI` is set, a missing `agy` fails it.
  - Check f: the eight reference documents of `docs/reference/` exist.
  - Check h: the current version of the setup skill stands in four places that agree:
    `CURRENT_VERSION` in `skills/setup/check_config.py`, the last step of `STEPS` in
    `skills/setup/migrate_config.py`, the last heading `## Version <n>` of
    `skills/setup/MIGRATE.md` and the first line `version: <n>` of `examples/i2c.yaml`.
  - Check i: no file of the kit names a key or a block of the old form of `i2c.yaml`; the
    migration guide and the migration program are left out.

  The test `test_setup_version.py` keeps a stored record of the current version under
  `maintainer/fixtures/setup-version/<n>/`: the keys that the check script accepts, and the SHA-256
  of each example file that setup copies into a repo. The test fails when a key or one of those
  files differs from the record, and its message names what the change owes: a new version, a step
  of the migration program and a section of the migration guide. `test_migrate_config.py` runs each
  step of the program on an old example file.
  Run `python3 -I -B maintainer/check_tree.py`.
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
  Put the venv outside the repo:
  `python3 -m venv --system-site-packages ~/.cache/i2c-site-venv` (the unit tests also need PyYAML,
  which the venv then takes from the system site), then
  `~/.cache/i2c-site-venv/bin/python -m pip install --require-hashes -r maintainer/requirements-site.txt`,
  then run the build and the unit tests with `~/.cache/i2c-site-venv/bin/python`. Without the packages, the build
  and its tests print one SKIP line and pass. When the environment variable `CI` is set, a
  missing package fails them. CI installs the packages the same way and builds into a temp
  folder; `.github/workflows/pages.yml` builds into `_site` and deploys it on a push to `main`.
- `run_tests.py` runs the suite: each `maintainer/test_*.py` file in a process of its own, in
  parallel. Run `python3 maintainer/run_tests.py` from the repo root. `--jobs N` sets how many files
  run at once (default: the number of CPUs), and each `pattern` argument keeps only the files whose
  name holds it. It prints one line for each file and a summary, and exits 0 when every file passes,
  1 when one fails or errors, and 2 on a bad argument.
- `test_check_page.py` tests `check_page.py` against synthetic fixture pages and the real repo.

An optional file, `maintainer/private-words.txt`, adds a maintainer's own search words to the
leak checks. Git ignores it. Each line is `<label>`, a tab, then `<regex>`. A line that starts
with `#` is a comment. Without the file, both scripts say so in one line and run the generic checks.

## Save new answers for the fixtures of the library check

The tests of the script `skills/library-check/library_check.py` replay saved answers, in `maintainer/fixtures/library-check/`, one folder for each case.

1. Run the script with no `--answers`, on a public library, with an `--out` outside the repo.
2. Copy `<out>/answers/` to `maintainer/fixtures/library-check/<system>-<name>-<version>/`.
3. Replace each name and each mail address of a person in the files with a neutral value such as `maintainer-1` and `redacted`. Keep each file as JSON with the four keys `url`, `request`, `status` and `body`, and keep the count of maintainers.
4. For a service that gave no answer in the case, leave its file out.

A saved answer counts only when its `url` and its `request` equal what the script would send, so change neither.
