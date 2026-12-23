## ADDED Requirements

### Requirement: CI builds the hosted platform
The CI workflow SHALL build the sandbox image and the hub image of `platform/` on each pull request to `main` and on each push to `main`, and SHALL push neither. It SHALL run the tests of `platform/` within the unit tests of `maintainer/`, with a Go toolchain and a `talosctl` at pinned versions, and SHALL need no secret for them.

#### Scenario: A pull request that breaks an image
- **GIVEN** a pull request that changes `platform/sandbox/Dockerfile` so that the build fails
- **WHEN** the CI workflow runs
- **THEN** the job fails, no image is pushed, and the pull request cannot merge
