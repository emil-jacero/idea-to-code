# plugin-release Specification

## Purpose

Defines how the idea-to-code plugin is tested, versioned, released and installed: the checks that run on each change, the version rule, the release pull request, the `stable` branch that people install, the release credential and the protections of the repo.

## Requirements

### Requirement: Checks on each change
A CI workflow SHALL run on each pull request to `main` and on each push to `main`. It SHALL run the maintainer checks (`maintainer/check_tree.py` and the unit tests of `maintainer/`), `claude plugin validate --strict` on the repo root, an install of the plugin from the marketplace of the repo in an empty home folder, `agy plugin validate --strict` on the repo root, and `actionlint` on the workflow files. The workflow SHALL need no secret. Its result SHALL be a required check of `main`.

#### Scenario: A pull request with a broken skill link
- **GIVEN** a pull request that adds a link to a file that does not exist in `skills/`
- **WHEN** the CI workflow runs
- **THEN** the job fails, and the pull request cannot merge

#### Scenario: A pull request from a fork
- **WHEN** a person opens a pull request from a fork, with no access to the secrets of the repo
- **THEN** every check of the CI workflow runs and reports its result

#### Scenario: The install smoke test
- **WHEN** the CI workflow adds the marketplace from the checkout and installs `idea-to-code@idea-to-code` in an empty home folder
- **THEN** the install lists every skill of `skills/`

### Requirement: Pinned tools in CI
The CI workflow SHALL install `agy` from a pinned release asset of Google, and SHALL check its SHA-256 before it runs it. It SHALL install the Claude Code CLI at a pinned version. Each action of every workflow SHALL be pinned by a full commit SHA. Each workflow SHALL grant `contents: read` at the top, and a job SHALL get a write permission only where it writes.

#### Scenario: A changed agy download
- **GIVEN** a release asset whose SHA-256 differs from the pin
- **WHEN** the CI workflow installs `agy`
- **THEN** the job fails before it runs the binary

#### Scenario: An action by tag
- **GIVEN** a workflow step that uses an action by a tag such as `@v4`
- **WHEN** a person reviews the workflow files
- **THEN** the step is a defect: every `uses:` names a 40-character commit SHA

### Requirement: The version rule
The `version` of each plugin manifest SHALL be `MAJOR.MINOR.PATCH` of SemVer 2.0.0, with no pre-release part, no build part and no `v` prefix. While the major version is 0, a breaking change SHALL bump the minor version, and any other change the patch or the minor version, as the commit type says. A move to 1.0.0 SHALL be a decision of the owner.

#### Scenario: A pre-release version
- **GIVEN** a manifest whose `version` is `0.3.0-rc.1`
- **WHEN** the tree check runs
- **THEN** the tree check fails and names the manifest and the field

#### Scenario: A version with a prefix
- **GIVEN** a manifest whose `version` is `v0.2.0`
- **WHEN** the tree check runs
- **THEN** the tree check fails and names the manifest and the field

#### Scenario: A breaking change before 1.0.0
- **GIVEN** the last release is 0.2.0, and a commit `feat!:` merged since
- **WHEN** the release pull request is made
- **THEN** it proposes 0.3.0

### Requirement: The release pull request
Each release SHALL come from a release pull request that release-please keeps open on `main`. The pull request SHALL set the next version in both plugin manifests and add the entries of `CHANGELOG.md`. Its merge SHALL make the tag `vX.Y.Z` and a GitHub release with the same notes. No release SHALL be made by hand, and no pre-release version SHALL be made.

#### Scenario: A feature merged
- **GIVEN** the last release is 0.2.0, and a commit `feat:` merged since
- **WHEN** the release workflow runs on `main`
- **THEN** a release pull request proposes 0.2.1 or 0.3.0, as the version rule says, with both manifests at that version

#### Scenario: The release pull request merges
- **WHEN** the owner merges the release pull request for 0.3.0
- **THEN** the tag `v0.3.0` points at the merge commit, and a GitHub release `v0.3.0` holds the changelog entries

### Requirement: The stable branch
People SHALL install the plugin from the branch `stable`. Only the release workflow SHALL move `stable`, to the commit of each release, as a fast-forward. `main` SHALL be the branch of work in progress, and a person who tests unreleased work SHALL install from `main` by name.

#### Scenario: A merge between releases
- **GIVEN** a commit merged to `main` after the release 0.3.0
- **WHEN** a person installs the plugin from `stable` in either harness
- **THEN** the person gets the content of `v0.3.0`, and the merged commit is not in it

#### Scenario: A release moves stable
- **WHEN** the release workflow makes the release 0.3.0
- **THEN** `stable` points at the commit of the tag `v0.3.0`

#### Scenario: A push to stable by a person
- **WHEN** a person, not the release App, pushes a commit to `stable`
- **THEN** GitHub refuses the push

### Requirement: The release credential
The release workflow SHALL run release-please and the move of `stable` with a token of a GitHub App of the owner, made for each run. The App SHALL be installed on this repo only. The token SHALL NOT be a personal access token, and SHALL NOT be the default `GITHUB_TOKEN`.

#### Scenario: CI on the release pull request
- **WHEN** release-please opens or updates the release pull request
- **THEN** the CI workflow runs on it with no manual start

### Requirement: Fixed tags and releases
A ruleset SHALL forbid the update and the deletion of each tag `v*`, and immutable releases SHALL be on. A bad release SHALL be fixed by the next version, never by a moved tag.

#### Scenario: A tag delete
- **WHEN** a person tries to delete the tag `v0.2.0`
- **THEN** GitHub refuses the delete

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

### Requirement: The Inbox tests run with and without plannotator
The unit tests of the Inbox reader SHALL run `context-inbox read` against fixture copies of the files of Plannotator's Inbox, in every environment. On a machine where the real `plannotator` is installed, they SHALL also run the same read against a scratch Inbox that the real `plannotator` wrote, set by `PLANNOTATOR_DATA_DIR`, and SHALL write nothing to the Inbox of the person. The CI workflow SHALL NOT install `plannotator` and SHALL need no secret for these tests.

#### Scenario: CI has no plannotator
- **WHEN** the CI workflow runs the unit tests
- **THEN** the Inbox tests with the fixtures pass, and the tests of the real `plannotator` are reported as skipped

#### Scenario: A local run with plannotator
- **WHEN** a maintainer runs the unit tests on a machine where `plannotator` is installed
- **THEN** the tests of the real `plannotator` run against a scratch Inbox, and the Inbox of the maintainer holds no new message

### Requirement: The suite holds no word test
No test file under `maintainer/` SHALL hold a test whose assertion searches the prose of a Markdown or text file. A test that runs code, or that parses a file that a tool reads (YAML, JSON, a workflow or a manifest), MAY stay. Verify's reader SHALL check this rule.

#### Scenario: A test that runs a script
- **WHEN** a test runs `skills/setup/migrate_config.py` on a fixture and asserts on its exit code and output
- **THEN** it stays in the suite

#### Scenario: A test that searches a skill
- **WHEN** a test reads `skills/build/SKILL.md` and asserts that a sentence is in it
- **THEN** verify's reader names the test as a fault of the change that added it

### Requirement: CI builds the hosted platform
The CI workflow SHALL build the sandbox image and the hub image of `platform/` on each pull request to `main` and on each push to `main`, and SHALL push neither. It SHALL run the tests of `platform/` within the unit tests of `maintainer/`, with a Go toolchain and a `talosctl` at pinned versions, and SHALL need no secret for them.

#### Scenario: A pull request that breaks an image
- **GIVEN** a pull request that changes `platform/sandbox/Dockerfile` so that the build fails
- **WHEN** the CI workflow runs
- **THEN** the job fails, no image is pushed, and the pull request cannot merge
