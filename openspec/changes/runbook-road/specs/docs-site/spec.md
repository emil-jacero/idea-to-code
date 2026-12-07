## MODIFIED Requirements

### Requirement: The site holds the reader documents
The site SHALL hold one HTML page for each of 14 files, at its repo path with `.html` in place of `.md`: `README.md`, the ten documents of `docs/reference/`, `examples/project-rules.md`, `examples/verify.md` and `profiles/TEMPLATE.md`. It SHALL hold each SVG file of `diagrams/` at the same path, and no page for any other Markdown file.

#### Scenario: The real tree builds into the site
- **WHEN** the build runs on the repo tree
- **THEN** the site holds the 14 pages at their paths, every SVG of `diagrams/` and one stylesheet

#### Scenario: A skill file gets no page
- **WHEN** the build runs on the repo tree
- **THEN** the site holds no file under `skills/`

### Requirement: Links to a page stay on the site
In the site's copy of each page and of the walkthrough, a link to one of the 14 files SHALL become a relative link to its page, with the same anchor. This SHALL hold for a relative link and for a link into this repo's `main` branch on GitHub (the `repository` address of `.claude-plugin/plugin.json` and `/blob/main/`). A link to `workflow.html` SHALL point to the site root.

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
