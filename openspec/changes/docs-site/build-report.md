# Build report: docs-site

Base: main

The working branch is `build/docs-site`. At the start, the fresh-base check printed `BEHIND: 1 commits of origin/main are missing`: the release commit of 0.3.0. The branch is not the default branch, so the build went on.

## Slices and commits

- S1, The site build
  - `c3f67a5` test(docs-site): cover the site build, its links, alerts and anchors
  - `3202158` docs(docs-site): build the reader pages and the walkthrough into a site
- S2, The top bar and the stylesheet
  - `5e3dd10` test(docs-site): cover the top bar, the page title and the stylesheet
  - `33d551c` docs(docs-site): add the top bar, page titles and the shared stylesheet
  - Evidence of task 2.3: screenshots of `docs/reference/build.html`, light and dark, from a local build served by `python3 -m http.server`. They are in the run folder, `scratch/s2-build-light.png` and `scratch/s2-build-dark.png`. Both show the top bar and an Important callout.
- S3, Publication and CI
  - `7bbe7ae` test(docs-site): cover the pages workflow, the ci build and the readmes
  - `e18825d` ci(docs-site): publish the site from main and build it in ci
  - Pins: `actions/configure-pages` v6.0.0 `45bfe0192ca1faeb007ade9deae92b16b8254a0d`, `actions/upload-pages-artifact` v5.0.0 `fc324d3547104276b827a68afc52ff2a11cc49c9`, `actions/deploy-pages` v5.0.1 `368f82528645a54fb793d4d04e342629a3f51346`.
- S4, The build skips without its packages (a fix slice, see Bugs and fix slices)
  - `1abf8f6` test(docs-site): cover the build skip without its packages
  - `29573e2` fix(docs-site): skip the site build without its packages outside ci

The first tests commit, `c3f67a5`, carries the change folder with `gates.json`.

## Assumptions of the writers

S1 test writer:

- Does the fixture need all 13 pages? The fixture tree holds all 13 files, most with a bare heading.
- Is `site.css` asserted in S1? Only that it exists.
- Which output files may exist? Exactly `index.html` and the 13 pages as HTML, and no `.md` file.
- Where does `<repository>` come from? The fixture manifest uses `https://example.test/owner/kit`, so the address is read from `plugin.json`.
- Which form of the link does the failure name? Either `build.html#no-such-heading` or `build.md#no-such-heading`, with `docs/reference/README.html`.
- What does the callout look like? The class `markdown-alert-important`, the title `Important`, the text, and no literal `[!IMPORTANT]`.
- A link to `workflow.html` is accepted as `../../` or `../../index.html`.
- `git status` is compared before and after the build, because the tree held the uncommitted change folder.
- `--tree` defaults to the repo root.

S1 code writer:

- Every page has a constant title in S1; S2 adds the title from the first heading.
- A `<repository>/blob/main/<path>` link to a file with no page stays as it is.
- A relative link that leaves the repo stays as it is, and the output check reports it.
- A root-relative link (`/x`) counts as external.
- A heading that `check_tree.py` gives no anchor (a setext heading, one in a quote or list) gets no id.

S2 test writer:

- Any link spelling that resolves to the target is accepted.
- The top bar is every link before the first `<main`, exactly three.
- The fixture's `workflow.html` holds a `:root` block and the dark media block; light and dark tokens are asserted by name and value. The third block, `:root[data-theme="dark"]`, is not asserted, because the design names only two.
- The font link is the exact `href` of `workflow.html`, as a `<link>` on each page.
- The title is the first heading with inline markup removed; `index.html` gets no top bar.

S2 code writers:

- Only the light `:root` block and the dark media block are copied into `site.css`.
- A page with no first heading gets the site name as its title.
- The callout colours: note `--agent`, tip `--pass`, important `--owner` on `--owner-tint`, warning `--fail`, caution `--req` on `--req-tint`.
- The three top-bar links have one neutral style.

S3 test writer:

- The pin and actionlint checks of `pages.yml` come from the existing tests that glob `.github/workflows/`.
- The install step holds `pip install`, `--require-hashes` and `-r maintainer/requirements-site.txt`; the CI build writes into `RUNNER_TEMP`, `/tmp` or `mktemp`.
- Only `secrets.GITHUB_TOKEN` is allowed, and `secrets: inherit` is refused.
- The maintainer README tests sit in `maintainer/test_check_page.py`, which already reads that file.

S3 code writers:

- Does `python3 -m pip install` into the system python work on `ubuntu-latest`? Assumed not (PEP 668), so both workflows install into a venv and put its `bin` on the PATH. This differs from the literal command of `design.md` in the venv only.
- The CI venv uses `--system-site-packages`, because `maintainer/test_config_doc.py` and `skills/setup/check_config.py` import PyYAML from the system python. `pages.yml` keeps a bare venv: the build needs no PyYAML (checked by a build in a bare venv).
- The runner's system python keeps PyYAML, as it does today.

S4 test and code writers:

- One SKIP line counts stdout and stderr together; the site folder may be absent or empty.
- Under `CI`, the message starts with `FAIL` and names `maintainer/requirements-site.txt`; `CI` counts as set when it is not empty.

## Bugs and fix slices

- S2, before the code commit: the first link of the top bar read `idea-to-code`, but the spec names it Walkthrough. A fresh code writer corrected the label.
- S3, before the code commit: the CI venv had no system site packages, so `python3 -m unittest` in CI would fail on `import yaml` (repro: a plain venv with the site packages, then `python -m unittest maintainer.test_config_doc` gave `FAILED (errors=1)`). A fresh code writer added `--system-site-packages` and corrected `maintainer/README.md`.
- Fix slice S4: `maintainer/build_site.py`, committed in S1, exited 1 without `markdown-it-py` also when `CI` was unset. `design.md` says the build prints one SKIP line and passes there. S4 corrects it.

Leads: none.

## Disputed tests

None.

## Guard tests

- S1 `FixtureLinks.test_template_source_is_unchanged`: The template's GitHub links stay on the site (`profiles/TEMPLATE.md` is unchanged).
- S2 `FixtureFrame.test_every_page_links_the_one_shared_stylesheet`: One stylesheet follows the walkthrough (each page links the one `site.css`).
- S3 `test_ci_runs_on_a_pull_request_to_main` and `test_ci_does_not_deploy`: A pull request does not publish (CI side).
- S3 `APullRequestThatAddsABrokenLink.test_the_build_fails_and_names_the_page_and_the_link`: A pull request that breaks the site (the build of S1 already refuses the link).
- S3 `test_each_line_of_the_requirements_file_has_an_exact_version_and_a_hash` and `test_the_requirements_file_names_the_two_packages_of_the_build`: A Python package without a hash (the file of S1).
- S4 `test_without_ci_it_writes_no_site` and `test_with_ci_it_fails_and_names_the_requirements_file`: the behaviour that stays in the Done when line of S4.

## Base and checkout failures

None. Before the first slice, the test command passed (258 tests) and the check command passed.

## Failed checks

None. Every red check, test lock, test command and check command passed on its first run.

## Stops

None. The machine slept for about an hour during S3; the work in the tree was checked again (test lock, the full test command, actionlint) and the build went on.

## Rules lines

- Project rules: defaults
- Check command: `python3 -I -B maintainer/check_tree.py && python3 -I maintainer/check_page.py`, passed before each code commit.

## Not checked in the build

- The CI run of the pull request that builds the site (a Done when line of S3): it runs only after a push.
- The live deploy: Release acceptance in `design.md`.

### Answers

None.

## Fix round

Base: main

Verify found one finding. It went to the route Fix.

- `maintainer/README.md` told maintainers to make the site venv as `.venv` in the repo root. `check_tree.py` reads every file under the root, so with that venv the check command failed (check 7 and check 9 on files of the venv). A fresh code writer moved the venv to the folder `i2c-site-venv` in the cache folder of the home folder, outside the repo, and said why. No other text of the diff named `.venv` in the root.
  - `f087e28` docs(docs-site): keep the site venv outside the repo tree

The code writer started from `d819e68`. Its assumption: which path outside the repo? That cache folder, a fixed path for each user that needs no variable. It reported no disputed test, no bug fixed and no bug left.

Test lock against `d819e68`: no test file changed. Test command: 321 tests, OK. Check command: passed before the commit.

Leads of verify (no fix): the stage frame tables of the phase documents render an empty header row, as GitHub does; a page with no first heading gets the site name as its title; `PAGES` is in `build_site.py` and in `test_build_site.py`; the venv install step is in `ci.yml` and in `pages.yml`; `tokens` in `build()` holds CSS blocks; the README names the site in a code span, not as a link; `design.md` still names a plain `python3 -m pip install` for both workflows.

- Project rules: defaults
- Check command: `python3 -I -B maintainer/check_tree.py && python3 -I maintainer/check_page.py`, passed.

### Answers

None.
