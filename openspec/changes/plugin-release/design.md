# Design

## Context

Both harnesses take the plugin from the default branch with no ref. Claude Code adds the marketplace of this repo, whose one entry has the source `./`, and offers an update only when the `version` of `plugin.json` changes. `agy` 1.5.24 makes a shallow clone of the default branch, records no ref, and has no update command: a person uninstalls and installs again. Neither harness checks the `version` against SemVer. The research notes are `evidence/01-claude-plugin-release` and `evidence/02-agy-plugin-release`.

The repo checks itself with two scripts in `maintainer/`. `check_tree.py` check b reads the three JSON manifests and fails when the shared fields of the two `plugin.json` files differ. Check d runs `agy plugin validate --strict`, and prints SKIP when `agy` is not on the PATH. On a clean checkout of `2923a21`, all 17 checks and the unit tests pass. No workflow runs them.

The decisions of the owner stand in `questions.yaml` of this change folder. This document states what follows from them.

## Goals / Non-Goals

**Goals:**

- Each change to `main` is checked by both harnesses' own validators before it merges.
- A person in either harness installs and updates only released versions.
- A version number always means the same content.

**Non-Goals:**

- No listing in the Antigravity Marketplace: it is a partner intake form, not a registry (`evidence/02-agy-plugin-release`).
- No `claude plugin eval` in CI: it needs an API key and pays for each run.
- No tags of the form `idea-to-code--vX.Y.Z` from `claude plugin tag`: they serve version ranges between plugins, and no plugin depends on this one.
- No icon, though both validators note that it is missing.

## Decisions

### Where the version lives

The `version` stands only in the two `plugin.json` files (rule: the `harness-support` spec). `marketplace.json` holds none: Claude Code takes `plugin.json` first, and `claude plugin validate --strict` fails when the two disagree (`evidence/01-claude-plugin-release`).

### The version rule in check b

Check b gets one more rule: the `version` of each `plugin.json` matches `^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$`, the core of SemVer 2.0.0 with no leading zero. A miss fails with the file, the line of `"version"` and the value. The rule that the two manifests agree stays as it is.

### Check d in CI

When `agy` is not on the PATH, check d prints SKIP, except when the environment variable `CI` is set: GitHub Actions sets `CI=true`. Then it fails with "agy is not on the PATH". A local run without `agy` keeps working; a CI job that lost its `agy` step cannot pass in silence.

### The CI workflow

`.github/workflows/ci.yml` runs on `pull_request` to `main` and on `push` to `main`, with `permissions: contents: read` and no secret. One job, `check`, on `ubuntu-latest`:

1. Check out the repo.
2. Install `agy` 1.5.24 from the GitHub release of `google-antigravity/antigravity-cli`: download `agy_cli_linux_x64.tar.gz`, compare its SHA-256 with the pin in the workflow, unpack it onto the PATH. A pin change is a commit of its own.
3. Install Claude Code with `npm install -g @anthropic-ai/claude-code@<pin>`.
4. Run `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest`.
5. Run `claude plugin validate --strict .`.
6. In an empty `HOME`, run `claude plugin marketplace add ./` and `claude plugin install idea-to-code@idea-to-code`, and compare the listed skills with `skills/`.
7. Run `actionlint` on `.github/workflows/`.

The job name is the required check of the `main` ruleset. A path filter is not used, so the required check always reports.

### The release workflow

`release.yml` runs on `push` to `main`. Job `release`:

1. Make an App token with `actions/create-github-app-token`, from the repo variable `RELEASE_APP_ID` and the secret `RELEASE_APP_PRIVATE_KEY`.
2. Run `googleapis/release-please-action` with that token, in manifest mode.

Job `stable` runs when the first job reports `release_created`. It checks out the tag with the App token and runs `git push origin <tag commit>:refs/heads/stable`, with no force: a push that is not a fast-forward fails, and the job fails with it.

`release-please-config.json`:

```json
{
  "packages": {
    ".": {
      "release-type": "simple",
      "bump-minor-pre-major": true,
      "include-component-in-tag": false,
      "extra-files": [
        { "type": "json", "path": ".claude-plugin/plugin.json", "jsonpath": "$.version" },
        { "type": "json", "path": ".antigravity-plugin/plugin.json", "jsonpath": "$.version" }
      ]
    }
  }
}
```

`.release-please-manifest.json` holds `{ ".": "0.1.0" }`. `simple` writes `CHANGELOG.md` and updates `version.txt` only when that file exists, so the repo needs none (`evidence/01-claude-plugin-release`). The JSON updater skips a file that holds no `version`, with no error: the new version rule of check b catches a manifest that the bump missed, because the two then disagree.

`bump-patch-for-minor-pre-major` stays off: a `feat:` in 0.x bumps the minor version. With `bump-minor-pre-major`, a `feat!:` at 0.2.0 gives 0.3.0, not 1.0.0.

### The stable branch and the install lines

Claude Code reads a `ref` on a `github` marketplace source, and `marketplace add` takes `owner/repo#ref` (code.claude.com, settings reference and marketplace reference). `agy plugin install` of a `/tree/<branch>` URL installs that branch (`evidence/03-agy-install-branch-url`). So:

- Claude Code: `/plugin marketplace add emil-jacero/idea-to-code#stable`, and in `.claude/settings.json` the source `{ "source": "github", "repo": "emil-jacero/idea-to-code", "ref": "stable" }`.
- `agy`: `agy plugin install https://github.com/emil-jacero/idea-to-code/tree/stable`.
- A tester names `#main` or `/tree/main`.

`README.md` holds the commands; `docs/reference/setup.md` names the branch in its table of install, repo setup and update. Both say how a person who added the marketplace before moves to `stable`: remove the marketplace and add it again with `#stable`, or, for `agy`, uninstall and install from the `/tree/stable` URL. The checked `agy` version becomes 1.5.24.

The first `stable` is made by hand at the head of `main` before the docs change merges, so that the install lines never name a branch that does not exist.

### The repo settings

Made by the owner, in this order, before the first release:

1. A GitHub App on the owner account, with the permissions Contents (read and write) and Pull requests (read and write), installed on this repo only. Its id as the repo variable `RELEASE_APP_ID`, its private key as the secret `RELEASE_APP_PRIVATE_KEY`.
2. The branch `stable` at the head of `main`.
3. Ruleset `main`: pull request required, the required check `check`, no force push, no delete.
4. Ruleset `stable`: only the App bypasses; no force push, no delete. Every other push is refused.
5. Ruleset `release tags`: target `v*`; restrict update and delete with no bypass. Creation stays open to the App.
6. Immutable releases on, in the settings of the repo.

The build gives these steps as a walk-through with the `wizard` skill, because only the owner can do them.

### Workflow hardening

Each `uses:` names a full commit SHA, with the version in a comment. The SHAs of `actions/checkout`, `actions/setup-node`, `actions/create-github-app-token` and the release-please action stand in `evidence/01-claude-plugin-release`; the build checks each against the tag it names before it writes it. `permissions: contents: read` stands at the top of each workflow, and the release jobs ask for `contents: write` and `pull-requests: write` on the job only.

### The specs that the search found

The search for version, manifest, install, update, marketplace, tag, release and `stable` found `harness-support`. Its requirement Supported harnesses installs from the repository with no branch, and its scenario Install in Antigravity names the URL of the default branch: the change makes both false, so both get a MODIFIED delta. Its requirement Antigravity manifest asks for a `version` with no form: the delta adds the version rule. Its requirement Setup docs cover each harness stays true: the change edits the two files it names. No requirement of `workflow-docs`, `question-ledger`, `run-folder` or `side-steps` names a version, an install or a release.

### Assumptions for the plan gate

- The App token can push to `stable` past the ruleset, as the bypass actor of the ruleset. Settled at the first release (S4).
- `claude plugin marketplace add ./` in an empty `HOME` works with no sign-in in GitHub Actions, as it did locally (`evidence/01-claude-plugin-release`). Settled by the first CI run (S2).
- `actionlint` runs from its own pinned release binary with a checked SHA-256, as `agy` does. A build choice, not an owner decision.
- The action SHAs of the research note are still the release tags they name. The build checks them.

## Risks / Trade-offs

- [The first release fails half way, after the tag] The tag stays. The next version, 0.2.1, is the fix (owner answer: a failed first release costs one number).
- [People who added the marketplace before stay on `main`] The README and `docs/reference/setup.md` say how to move. Until they move, they get work in progress as before.
- [The `agy` pin goes stale] The pin is one line with its digest. A new `agy` is a commit that changes both, and the CI run of that commit proves it.
- [A missed manifest in `extra-files`] The two manifests then disagree, and check b fails on the release pull request.

## Migration Plan

1. Land S1 to S3 through one pull request. The owner makes the repo settings and the first `stable` (S4) before its merge.
2. The first push to `main` after the merge opens the release pull request for 0.2.0.
3. Merge it. The checklist of S4 proves the release.

Rollback: delete the two workflow files. Tags and releases stay, by the ruleset.

## Slices

### S1: The version rule and check d in CI
Delivers: scenarios A pre-release version, A version with a prefix, Manifests drift apart; check d fails under `CI` with no `agy`
Seam: `maintainer/check_tree.py` run with `--tree` on fixture trees by the unit tests of `maintainer/` (owner answer: check b, tested by fixture trees)
Depends on: none
Done when: `maintainer/test_release_checks.py` fails on the tree of `main` for `0.3.0-rc.1`, `v0.2.0`, `1.0` and two different versions, and for `CI=true` with no `agy`, and passes after the change; `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass

### S2: The CI workflow
Delivers: scenarios A pull request with a broken skill link, A pull request from a fork, The install smoke test, A changed agy download, An action by tag
Seam: `actionlint` on the workflow files, then the run of the CI workflow on the pull request of this change (owner answer: lint, then the real run)
Depends on: S1
Done when: `actionlint` passes; the CI workflow runs green on the pull request; a scratch commit with a broken link in `skills/` makes it fail, and is then removed

### S3: The release workflow and the install docs
Delivers: scenarios A feature merged, A breaking change before 1.0.0, Install in Claude Code, Install in Antigravity (the docs)
Seam: `actionlint` on the workflow files, then the first real release (owner answer: lint, then the real release)
Depends on: S2
Done when: `actionlint` passes; `release-please-config.json` and `.release-please-manifest.json` parse; `README.md` and `docs/reference/setup.md` name `stable` for both harnesses and the way to move; `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass

### S4: The repo settings and the first release
Delivers: scenarios The release pull request merges, A release moves stable, A push to stable by a person, CI on the release pull request, A tag delete, A merge between releases
Seam: the first real release, 0.2.0, run by hand (owner answer: the first release is the acceptance test)
Depends on: S3
Done when: the tag `v0.2.0` and its GitHub release exist; both manifests on `main` hold `0.2.0`; `stable` points at the commit of `v0.2.0`; a person's push to `stable` and a delete of `v0.2.0` are refused; the plugin installs from `stable` in Claude Code and in `agy` in an empty home folder; the findings stand in `evidence/04-first-release/README.md` of this change folder
