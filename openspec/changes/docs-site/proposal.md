# Proposal

## Why

GitHub shows `workflow.html` as source, so a reader has to download the file or clone the repo to see the walkthrough (`README.md`, the reading table). The reference documents read well on GitHub, but the walkthrough links to them as `.md` files, which only work in a clone. The owner wants the walkthrough and the reader documents on one public site.

## What Changes

- A build script renders the reader documents to HTML and writes a static site to a folder. The walkthrough is the site root. The 13 pages are `README.md`, the nine documents of `docs/reference/`, `examples/project-rules.md`, `examples/verify.md` and `profiles/TEMPLATE.md`. The SVG files of `diagrams/` are copied.
- The build rewrites links: a link to one of the 13 pages, relative or into this repo's `main` on GitHub, becomes the relative `.html` page with its anchor. A link to any other file of the repo, such as a file under `skills/`, goes to that file on GitHub.
- GitHub alerts render as callouts. Heading ids are the anchors that GitHub gives, so every anchor that `check_tree.py` accepts works on the site. The build fails on a link of the output that names no page or no anchor of the output.
- Each generated page has a top bar (Walkthrough, Reference, Set up) and one shared stylesheet with the colour tokens of the walkthrough. Fonts come from Google Fonts, as in the walkthrough.
- A new workflow, `pages.yml`, builds the site on each push to `main` and deploys it to GitHub Pages at `https://emil-jacero.github.io/idea-to-code/`.
- The CI workflow installs the site build's Python packages from a hashed requirements file and runs the build on each pull request.
- The build uses one new Python package, `markdown-it-py`, with its dependency `mdurl`. It is the repo's first third-party Python package. It is pinned by version and SHA-256 and installed in CI only.
- `README.md` names the site in place of the note that GitHub shows the page as source. `maintainer/README.md` describes the build.

## Capabilities

### New Capabilities

- `docs-site`: the public site of the kit: which documents it holds, how their links and alerts render, the page frame, the build and its publication on GitHub Pages.

### Modified Capabilities

- `plugin-release`: the CI workflow also installs the pinned packages of the site build and runs the build on each change.

## Impact

- New: `maintainer/build_site.py`, `maintainer/requirements-site.txt`, `maintainer/site.css`, `maintainer/test_build_site.py`, `maintainer/test_pages_workflow.py`, `.github/workflows/pages.yml`.
- Changed: `.github/workflows/ci.yml`, `README.md`, `maintainer/README.md`.
- Unchanged: `workflow.html` and the Markdown sources. The build changes only its own copy of each file.
- Repo setting: Pages is on with the source GitHub Actions. The owner set it during explore.
