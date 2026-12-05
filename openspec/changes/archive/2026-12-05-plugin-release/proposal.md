# Proposal

## Why

The plugin has no release. Both harnesses install the default branch with no ref: Claude Code from the marketplace of this repo, `agy` from a shallow clone of `main`. So every merge reaches a new install at once, under the old version number, and nothing tests a commit before it lands. The repo has no CI, no tag, no GitHub release, no changelog and no ruleset.

The owner wants a proper release: GitHub Actions that test each change and publish each version, for Claude Code and Antigravity, with version numbers by SemVer 2.0.0.

## What Changes

- A CI workflow runs on each pull request and on `main`: the maintainer checks (`check_tree.py`, the unit tests), `claude plugin validate --strict`, an install of the plugin from the marketplace in an empty home folder, `agy plugin validate --strict` from a pinned binary with its SHA-256 checked, and `actionlint` on the workflow files. It needs no secret. It is a required check on `main`.
- The tree check refuses a manifest `version` that is not `MAJOR.MINOR.PATCH`: no pre-release part, no build part, no `v` prefix. Check d fails in CI when `agy` is missing, in place of SKIP.
- release-please cuts each release from a release pull request: the next version from the Conventional Commits, `CHANGELOG.md`, the `version` of both `plugin.json` files, the tag `vX.Y.Z` and the GitHub release. The plugin stays in 0.x: a breaking change bumps the minor version, and the next release is 0.2.0. No pre-release version is made.
- **BREAKING** A new branch, `stable`, is what people install. The release workflow moves it to each release commit, as a fast-forward. `main` becomes a work branch. A person who added the marketplace before this change adds it again with `#stable`; an `agy` user installs again from the `/tree/stable` URL.
- The release workflow runs as a GitHub App of the owner, with a short-lived token per run, so that CI runs on the release pull request and only the App moves `stable`.
- Rulesets protect the release: CI is required on `main`, only the App pushes `stable`, a `v*` tag is never updated or deleted, and immutable releases are on.
- `README.md`, `docs/reference/setup.md` and `maintainer/README.md` follow.

## Capabilities

### New Capabilities

- `plugin-release`: how the plugin is tested, versioned, released and installed: the CI checks, the version rule, the release pull request, the `stable` branch, the release credential and the repo protections.

### Modified Capabilities

- `harness-support`: both harnesses install from the `stable` branch, and the manifest `version` follows the version rule.

## Impact

- Files added: `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `release-please-config.json`, `.release-please-manifest.json`, `CHANGELOG.md` (written by the first release).
- Files changed: `maintainer/check_tree.py`, the unit tests of `maintainer/` with new fixture trees, `maintainer/README.md`, `README.md`, `docs/reference/setup.md`.
- Settings of the GitHub repo, made by the owner by hand: a GitHub App with its id and private key as repo secrets, three rulesets, immutable releases, and the first `stable` branch.
- People who installed from `main` keep getting `main` until they add the marketplace again with `#stable`, or install again from the `/tree/stable` URL.
- The open change `project-config-and-setup` also edits `README.md` and `docs/reference/setup.md`. The change that is built second merges those edits.
