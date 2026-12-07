## ADDED Requirements

### Requirement: CI builds the docs site
The CI workflow SHALL run the build of the docs site on each pull request to `main` and on each push to `main`, after the maintainer checks, without deploying it. A failed build SHALL fail the job.

#### Scenario: A pull request that breaks the site
- **GIVEN** a pull request that adds to `docs/reference/build.md` a link to `verify.md#no-such-heading`
- **WHEN** the CI workflow runs
- **THEN** the build of the docs site fails, names the page and the link, and the pull request cannot merge

### Requirement: Pinned Python packages in CI
A workflow that runs the build of the docs site or the unit tests of `maintainer/` SHALL install the Python packages of the build from `maintainer/requirements-site.txt` with hash checking on. Each line of that file SHALL name an exact version and a SHA-256.

#### Scenario: A Python package without a hash
- **GIVEN** a line of `maintainer/requirements-site.txt` with no `--hash=sha256:` part
- **WHEN** the CI workflow installs the packages of the site build
- **THEN** the install fails before the build runs
