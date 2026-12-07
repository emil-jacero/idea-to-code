# Design

## Context

See `proposal.md`, Why. Today:

- `workflow.html` is one self-contained page: an inline style with light and dark colour tokens, one inline script, IBM Plex from Google Fonts. Its relative links name `.md` files (`docs/reference/*.md`, `README.md#set-up`), and `maintainer/check_page.py` requires that each of them names a file of the tree. The source page therefore keeps its `.md` links, and only the site copy is rewritten.
- The reference documents hold 60 GitHub alerts, 56 links into `skills/` and 8 `<img>` links to SVGs of `diagrams/`. `README.md` holds 8 `<details>` blocks. `profiles/TEMPLATE.md` links into the reference with 67 absolute links to this repo's `main` branch, because owners copy the template into their own repos.
- `maintainer/check_tree.py` already computes the GitHub anchor of each heading (its `slug` and `heading_anchors`) and checks every relative link and anchor of these documents.
- CI runs on the Python standard library only. Pages is on, with the source GitHub Actions (`gh api repos/emil-jacero/idea-to-code/pages`: `build_type: workflow`).

## Goals / Non-Goals

**Goals:**

- One public site at `https://emil-jacero.github.io/idea-to-code/` with the walkthrough at the root and the 13 reader documents as pages, built from `main`.
- No link of the site that leads nowhere: the build refuses a broken link.

**Non-Goals:**

- A page for a file under `skills/`, `docs/design/`, `docs/research/`, `maintainer/` or `openspec/`. Their links go to GitHub.
- A version switch, or a site of the `stable` branch.
- A change to `workflow.html`, to a Markdown source, or to the fonts.

## Decisions

### markdown-it-py renders the pages

The build renders with `markdown-it-py` 4.3.0 and the preset `gfm-like2`, with `linkify` off. Evidence: `evidence/02-markdown-it-render/` rendered the 13 real files: 60 of 60 alerts as callouts, 8 of 8 `<details>` blocks, 34 tables, and 0 anchor misses with the slug of `check_tree.py`.

- `gfm-like2` is the preset that turns alerts on (`markdown_it/presets/__init__.py`, line 46). Plain `gfm-like` leaves them as quotes, so a test asserts the callout.
- `linkify` needs the extra package `linkify-it-py` and is not needed: the documents use explicit links.
- Alternatives (owner answer): the GitHub Markdown API needs network and gives no heading ids; pandoc adds a binary; the Pages Jekyll build most likely leaves alerts as plain quotes (`evidence/01-pages-markdown-rendering/`).

### Packages are pinned by hash, installed in CI only

`maintainer/requirements-site.txt` holds `markdown-it-py==4.3.0` and `mdurl==0.1.2`, each with its SHA-256 (`evidence/02-markdown-it-render/requirements.txt`). Both workflows install it with `python3 -m pip install --require-hashes -r maintainer/requirements-site.txt`. On a machine without the packages, the build and its tests print one SKIP line and pass. When the environment variable `CI` is set, a missing package fails them. This is the pattern of check d for `agy` (`maintainer/README.md`).

### Heading ids come from check_tree.py

The build imports `slug` and the fence detection of `maintainer/check_tree.py` and sets the id of each heading by its source line. So the anchors that `check_tree.py` validates in the sources are the anchors of the site, with no second slug rule to keep in step.

### The site keeps the repo's paths

Each page is at its repo path with `.html` (`docs/reference/build.html`). `index.html` is the walkthrough. `diagrams/*.svg` are copied to the same paths. So every relative link and image resolves under the `/idea-to-code/` prefix with no base URL, and the rewrite only changes `.md` to `.html`.

Link rewrite, in the site copy of each page and of the walkthrough:

| Link in the source | Link in the site |
|---|---|
| relative, to one of the 13 files | relative `.html` page, same anchor |
| `<repository>/blob/main/<one of the 13>` | relative `.html` page, same anchor |
| relative, to `workflow.html` | the site root, `index.html` relative to the page |
| relative, to `diagrams/*.svg` | unchanged |
| relative, to any other repo path | `<repository>/blob/main/<path>`, same anchor |
| external, or in-page `#anchor` | unchanged |

`<repository>` is the `repository` address of `.claude-plugin/plugin.json`, the address that `check_tree.py` uses for links into `main`.

### The build checks its own output

After writing, the build reads every `href` and `src` of the output that points into the site, and fails when the file or the anchor (an `id` of the target) is missing. The failure names the page and the link. This turns a broken site into a failed CI job on the pull request.

### The frame and the stylesheet

Each page is one HTML template in `maintainer/build_site.py`: the font link of `workflow.html`, `site.css`, a top bar (Walkthrough, Reference, Set up), and the rendered body. Its `<title>` is the text of the first heading. The build writes `site.css` as the token blocks of `workflow.html` (the `:root` block and its dark-mode media block, read from the page), followed by `maintainer/site.css`, whose rules use only `var(--...)` tokens. The tokens therefore have one home: the walkthrough. `site.css` also styles the alert callouts (`markdown-alert-*`).

### The Pages workflow

`.github/workflows/pages.yml` runs on `push` to `main` and on `workflow_dispatch`. It grants `contents: read` at the top. The `build` job checks out the repo, installs the pinned packages, runs the build into `_site` and uploads it with `actions/upload-pages-artifact`. The `deploy` job needs `build`, gets `pages: write` and `id-token: write`, runs in the environment `github-pages`, and deploys with `actions/deploy-pages`. A `concurrency` group `pages` with `cancel-in-progress: false` stops two deploys at once. Every `uses:` names a full commit SHA, checked against its tag in the build. The current releases are `configure-pages` v6.0.0, `upload-pages-artifact` v5.0.0 and `deploy-pages` v5.0.1 (`evidence/01-pages-markdown-rendering/`). `configure-pages` is used without `enablement`, because Pages is already on.

`ci.yml` gains two steps in its job `check`: install the pinned packages before the unit tests, and run the build into a temp folder after them.

### Assumptions for the plan gate

- The README row of `workflow.html` and the paragraph of `maintainer/README.md` are tested where the repo already tests these files: `maintainer/test_readme.py` and the maintainer README tests read them. These are the unit tests that read files, which the owner chose for the workflow.
- The `homepage` field of the plugin manifests is not changed.

## Risks / Trade-offs

- [The repo's first third-party package can break a local `python3 -m unittest`] → the tests skip with one line when the package is missing, and fail only under `CI`.
- [A Pages deploy fails after the merge, where no pull request check sees it] → the first deploy is checked by hand in Release acceptance; the workflow can be started again by hand.
- [The site describes `main` before a release reaches `stable`] → the owner chose `main`. The README keeps the note on how to install from `stable`.
- [Google Fonts sends each visitor's IP address to Google] → the owner chose to keep it, as the walkthrough does today.

## Migration Plan

Merge the pull request. The push to `main` runs `pages.yml`, and the site goes live. To roll back, revert the commit or turn Pages off in Settings.

## Release acceptance

After the merge, open `https://emil-jacero.github.io/idea-to-code/`, step through the walkthrough, follow its link to the reference, and follow one link into `skills/` to GitHub. Take a screenshot of a reference page with a callout, in light and in dark mode.

## Slices

### S1: The site build
Delivers: scenarios The root serves the walkthrough, The real tree builds into the site, A skill file gets no page, A link between reference documents, The walkthrough links to the rendered reference, The template's GitHub links stay on the site, A link into a skill, An alert renders as a callout, Heading ids match GitHub, A link to a missing heading fails the build
Seam: `maintainer/build_site.py` run with `--tree` on a small fixture tree and on the repo tree into a temp folder, with assertions on the written files (owner answer: the build command, fixture tree and real tree)
Depends on: none
Done when: `maintainer/test_build_site.py` fails before the build exists and passes after; `python3 maintainer/build_site.py --out <tmp>` exits 0 on the repo tree; `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass with the pinned packages installed

### S2: The top bar and the stylesheet
Delivers: scenarios A page carries the top bar, The stylesheet follows the walkthrough
Seam: `maintainer/build_site.py` run with `--tree` on a fixture tree and on the repo tree, with assertions on the written pages and `site.css` (owner answer: the build command, fixture tree and real tree)
Depends on: S1
Done when: the new tests of `maintainer/test_build_site.py` fail before the change and pass after; a screenshot of `docs/reference/build.html` from a local build, light and dark, shows the top bar and a callout; `python3 -m unittest` passes

### S3: Publication and CI
Delivers: scenarios A merge to main publishes the site (the workflow file), A pull request does not publish, A pull request that breaks the site, A Python package without a hash; the README row and the maintainer README
Seam: unit tests of `maintainer/` that read `.github/workflows/pages.yml`, `.github/workflows/ci.yml` and `maintainer/requirements-site.txt`, and `actionlint`; the build step of CI runs on the pull request (owner answer: a unittest that reads the workflow file, plus a CI build on every pull request). The live deploy is in Release acceptance.
Depends on: S1
Done when: `maintainer/test_pages_workflow.py` fails before the workflow exists and passes after; `actionlint` passes; `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass; the CI run of the pull request builds the site

### S4: The build skips without its packages
Delivers: the corrected behaviour of Packages are pinned by hash: on a machine without `markdown-it-py`, `maintainer/build_site.py` prints one SKIP line and exits 0, and when the environment variable `CI` is set it fails
Seam: `maintainer/build_site.py` run as a subprocess with the import of `markdown_it` blocked, with and without `CI`
Depends on: S1
Done when: with `markdown_it` blocked and `CI` unset, `python3 maintainer/build_site.py --out <tmp>` prints one line that starts with `SKIP`, exits 0 and writes no site; with `CI=1` the same run exits non-zero and names `maintainer/requirements-site.txt`
