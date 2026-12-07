# docs-site Specification

## Purpose

Defines the public site of the kit: the walkthrough and the reader documents as web pages, how their links, alerts and anchors render, the frame of each page, the build that writes the site, and its publication on GitHub Pages.

## Requirements

### Requirement: The walkthrough is the site root
The build SHALL write a static site to a folder that it is given. The site root `index.html` SHALL be the walkthrough of `workflow.html`, with its own frame and script. The build SHALL change no file of the repo.

#### Scenario: The root serves the walkthrough
- **WHEN** the build runs on the repo tree into an empty folder
- **THEN** the folder holds `index.html` with the screens of `workflow.html`, and `git status` shows no change in the repo

### Requirement: The site holds the reader documents
The site SHALL hold one HTML page for each of 13 files, at its repo path with `.html` in place of `.md`: `README.md`, the nine documents of `docs/reference/`, `examples/project-rules.md`, `examples/verify.md` and `profiles/TEMPLATE.md`. It SHALL hold each SVG file of `diagrams/` at the same path, and no page for any other Markdown file.

#### Scenario: The real tree builds into the site
- **WHEN** the build runs on the repo tree
- **THEN** the site holds the 13 pages at their paths, every SVG of `diagrams/` and one stylesheet

#### Scenario: A skill file gets no page
- **WHEN** the build runs on the repo tree
- **THEN** the site holds no file under `skills/`

### Requirement: Links to a page stay on the site
In the site's copy of each page and of the walkthrough, a link to one of the 13 files SHALL become a relative link to its page, with the same anchor. This SHALL hold for a relative link and for a link into this repo's `main` branch on GitHub (the `repository` address of `.claude-plugin/plugin.json` and `/blob/main/`). A link to `workflow.html` SHALL point to the site root.

#### Scenario: A link between reference documents
- **GIVEN** `docs/reference/README.md` links to `build.md#stage-3-tests-first`
- **WHEN** the build runs
- **THEN** `docs/reference/README.html` links to `build.html#stage-3-tests-first`

#### Scenario: The walkthrough links to the rendered reference
- **WHEN** the build runs on the repo tree
- **THEN** `index.html` links to `docs/reference/README.html` and to `README.html#set-up`, and holds no link to a `.md` file

#### Scenario: The template's GitHub links stay on the site
- **GIVEN** `profiles/TEMPLATE.md` links to `docs/reference/explore.md` on this repo's `main` branch on GitHub
- **WHEN** the build runs
- **THEN** `profiles/TEMPLATE.html` links to `../docs/reference/explore.html`, and `profiles/TEMPLATE.md` is unchanged

### Requirement: Links to other repo files go to GitHub
A relative link to an SVG of `diagrams/` SHALL stay relative. A relative link to any other file or folder of the repo that has no page SHALL become a link to that path on this repo's `main` branch on GitHub, with the same anchor.

#### Scenario: A link into a skill
- **GIVEN** `docs/reference/build.md` links to `../../skills/slice-build/CHECKS.md#fresh-base`
- **WHEN** the build runs
- **THEN** `docs/reference/build.html` links to `skills/slice-build/CHECKS.md#fresh-base` on the `main` branch on GitHub

### Requirement: Pages render as GitHub renders them
Each page SHALL render GitHub alerts as callouts with their title, and SHALL render tables, fenced code and the raw HTML of the source, such as `<details>`. Each heading SHALL carry the anchor that `maintainer/check_tree.py` computes for it, with `-1`, `-2` for a repeated heading. A web address in plain text SHALL stay plain text.

#### Scenario: An alert renders as a callout
- **GIVEN** a page that holds `> [!IMPORTANT]` followed by `> Ask the owner first.`
- **WHEN** the build runs
- **THEN** the page holds a callout of the kind important with the title `Important` and the text, and not the literal text `[!IMPORTANT]`

#### Scenario: Heading ids match GitHub
- **GIVEN** a page with the heading `## Stage 3: Tests first`, and a second heading `## Notes` after a first one
- **WHEN** the build runs
- **THEN** the first heading has the id `stage-3-tests-first`, and the second `## Notes` has the id `notes-1`

### Requirement: The build refuses a broken link
After it writes the site, the build SHALL check every link of the output that points into the site. When a link names a file that the site does not hold, or an anchor that its target does not hold, the build SHALL fail, exit non-zero, and name the page and the link.

#### Scenario: A link to a missing heading fails the build
- **GIVEN** a tree where `docs/reference/README.md` links to `build.md#no-such-heading`
- **WHEN** the build runs on that tree
- **THEN** the build fails, names `docs/reference/README.html` and the link, and exits non-zero

### Requirement: Each page has the top bar
Each of the 13 pages SHALL carry a top bar with three links, in this order: Walkthrough (the site root), Reference (`docs/reference/README.html`) and Set up (`README.html#set-up`). Its title SHALL be the text of its first heading.

#### Scenario: A page carries the top bar
- **WHEN** the build runs on the repo tree
- **THEN** `docs/reference/verify.html` holds the three links of the top bar in order, and its title is the text of the first heading of `docs/reference/verify.md`

### Requirement: One stylesheet follows the walkthrough
The 13 pages SHALL use one shared stylesheet. It SHALL hold the colour tokens of `workflow.html`, light and dark, with the same names and values, and SHALL load the fonts that `workflow.html` loads.

#### Scenario: The stylesheet follows the walkthrough
- **GIVEN** a tree where a colour token of `workflow.html` has a new value
- **WHEN** the build runs on that tree
- **THEN** the stylesheet of the site holds that token with the new value

### Requirement: The site is published from main
A workflow SHALL build the site on each push to `main`, and when a maintainer starts it by hand, and deploy it to GitHub Pages. Only its deploy job SHALL get `pages: write` and `id-token: write`, in the environment `github-pages`. Two runs SHALL NOT deploy at the same time. The workflow SHALL need no secret.

#### Scenario: A merge to main publishes the site
- **WHEN** a pull request merges into `main`
- **THEN** the workflow builds the site from that commit and deploys it, and `https://emil-jacero.github.io/idea-to-code/` serves the walkthrough

#### Scenario: A pull request does not publish
- **WHEN** a pull request is opened
- **THEN** the publication workflow does not run, and the CI workflow builds the site without deploying it
