# Tasks

## 1. The site build

- [x] 1.1 Add `maintainer/requirements-site.txt` with `markdown-it-py==4.3.0` and `mdurl==0.1.2` and the SHA-256 of each from `evidence/02-markdown-it-render/requirements.txt`; verify `python3 -m pip install --require-hashes -r maintainer/requirements-site.txt` succeeds in a fresh venv
- [x] 1.2 Add `maintainer/test_build_site.py`: tests that write a small fixture tree to a scratch folder (a `workflow.html` with a `:root` token block and `.md` links, a reference folder with an alert, a repeated heading, a link with an anchor, a link into `skills/`, an absolute link into `main`, an SVG in `diagrams/`, a `skills/` file and a `.claude-plugin/plugin.json`), run `maintainer/build_site.py --tree <fixture> --out <tmp>`, and assert on the written files for each scenario of S1 in `design.md`; one test builds the repo tree and asserts the 13 pages, the SVGs, `index.html` and no `.md` link in the output; one test with a link to a missing heading asserts the exit code and the named page and link; the module prints SKIP when `markdown_it` is missing and fails when `CI` is set; verify the tests fail
- [x] 1.3 Write `maintainer/build_site.py`: a CLI with `--out DIR` and `--tree DIR` (default: the repo root) that renders the 13 pages with `MarkdownIt("gfm-like2", {"linkify": False})`, sets heading ids with `slug` and the fence detection of `maintainer/check_tree.py`, rewrites links as the table in `design.md` says, writes `index.html` from `workflow.html` with its links rewritten, copies `diagrams/*.svg`, and checks every link of the output into the site; verify the tests of 1.2 pass
- [x] 1.4 Run the build on the repo tree into a temp folder and check that `git status` shows no change; verify `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass

## 2. The top bar and the stylesheet

- [x] 2.1 Add tests to `maintainer/test_build_site.py` for the scenarios A page carries the top bar and The stylesheet follows the walkthrough: the three links in order on each page, the `<title>` from the first heading, the font link of `workflow.html`, and each token of the fixture's `workflow.html`, light and dark, in `site.css` with its value; verify they fail
- [x] 2.2 Add the page template with the top bar to `maintainer/build_site.py`, and `maintainer/site.css` with rules that use only `var(--...)` tokens (layout, top bar, tables, code, the five `markdown-alert-*` callouts); the build writes `site.css` as the token blocks of `workflow.html` followed by `maintainer/site.css`; verify the tests of 2.1 pass
- [x] 2.3 Build the site locally, serve it with `python3 -m http.server` from the output folder, and take a screenshot of `docs/reference/build.html` in light and in dark mode as the evidence of the slice; verify the top bar and a callout show in both

## 3. Publication and CI

- [x] 3.1 Add `maintainer/test_pages_workflow.py`, with the helpers of `maintainer/test_ci_workflow.py`: `pages.yml` runs on `push` to `main` and `workflow_dispatch` and not on `pull_request`; `contents: read` at the top; a `build` job that installs `maintainer/requirements-site.txt` with `--require-hashes`, runs `maintainer/build_site.py`, and uploads with `actions/upload-pages-artifact`; a `deploy` job that needs `build`, has only `pages: write` and `id-token: write`, the environment `github-pages`, and `actions/deploy-pages`; a `concurrency` group with `cancel-in-progress: false`; no secret. Add tests that `ci.yml` installs the requirements with `--require-hashes` before the unit tests and runs the build after them, and that each line of `maintainer/requirements-site.txt` has an exact version and a `--hash=sha256:`; verify they fail
- [x] 3.2 Look up the commit SHA of the current release tag of `actions/configure-pages`, `actions/upload-pages-artifact` and `actions/deploy-pages` with `gh api repos/<owner>/<repo>/git/ref/tags/<tag>`, and write `.github/workflows/pages.yml` as `design.md`, The Pages workflow, says; verify the tests of 3.1 for `pages.yml` and `actionlint` pass
- [x] 3.3 Add the two steps to the job `check` of `.github/workflows/ci.yml`; verify the tests of 3.1 for `ci.yml`, the tests of `maintainer/test_ci_workflow.py` and `actionlint` pass
- [x] 3.4 In `README.md`, change the row of `workflow.html` in the reading table: it names the site `https://emil-jacero.github.io/idea-to-code/` in place of the note that GitHub shows the page as source, and still calls the page a walkthrough of one change; in `maintainer/README.md`, describe `build_site.py`, its packages and how to install them in a venv, and change the sentence that the scripts never write; verify `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass

## 4. The build skips without its packages

- [x] 4.1 Make `maintainer/build_site.py` print one SKIP line and exit 0 when `markdown_it` cannot be imported and `CI` is unset, and fail with a message that names `maintainer/requirements-site.txt` when `CI` is set; verify the tests of S4 and `python3 -m unittest` pass

## Workflow follow-up

- After the merge: Release acceptance in `design.md`, with the live site.
