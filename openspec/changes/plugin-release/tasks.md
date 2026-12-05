# Tasks

## 1. The version rule and check d in CI

- [ ] 1.1 Add `maintainer/test_release_checks.py`: tests that copy the tree to a scratch folder, change one manifest, and run `maintainer/check_tree.py --tree <copy>`; they read the exit code and the output, for a `version` of `0.3.0-rc.1`, `v0.2.0`, `1.0` and `0.2.0+build.5` in either `plugin.json`, for two manifests with different versions, and for a run with `CI=true` and no `agy` on the PATH; verify that they fail on the tree of `main`
- [ ] 1.2 In check b of `maintainer/check_tree.py`, refuse a `version` of a `plugin.json` that does not match the SemVer core with no leading zero, and name the file, the line and the value; verify the tests of 1.1 for the version pass
- [ ] 1.3 In check d, fail with "agy is not on the PATH" when the environment variable `CI` is set and `agy` is missing, and keep SKIP otherwise; verify all tests of 1.1 pass, and `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass
- [ ] 1.4 Describe the version rule of check b and the CI behaviour of check d in `maintainer/README.md`; verify `python3 -I -B maintainer/check_tree.py` passes

## 2. The CI workflow

- [ ] 2.1 Check each action SHA of `evidence/01-claude-plugin-release` against the tag it names (`gh api repos/<owner>/<repo>/git/ref/tags/<tag>`), and look up the SHA-256 of `agy_cli_linux_x64.tar.gz` of `agy` 1.5.24 and of the `actionlint` release asset from the GitHub release API; write the pins into the design note of this change folder if one differs
- [ ] 2.2 Write `.github/workflows/ci.yml` as `design.md`, The CI workflow, says: one job `check`, `permissions: contents: read`, every `uses:` by full SHA, `agy` and `actionlint` from pinned assets with a checked SHA-256, Claude Code at a pinned npm version, the maintainer checks, `claude plugin validate --strict .`, the install in an empty `HOME`, `actionlint`; verify `actionlint` passes locally on it
- [ ] 2.3 Push the branch and open the pull request; verify the CI run is green, then push a scratch commit with a broken link in `skills/`, verify the run fails, and remove the scratch commit with a new commit

## 3. The release workflow and the install docs

- [ ] 3.1 Add `release-please-config.json` and `.release-please-manifest.json` as `design.md`, The release workflow, says; verify both parse with `python3 -m json.tool`
- [ ] 3.2 Write `.github/workflows/release.yml`: job `release` with the App token and release-please in manifest mode, job `stable` that pushes the tag commit to `refs/heads/stable` with no force when `release_created` is true, `contents: read` at the top and write permissions on the jobs only, every `uses:` by full SHA; verify `actionlint` passes
- [ ] 3.3 In `README.md`, change the install, repo setup and update sections: the marketplace `emil-jacero/idea-to-code#stable`, the `ref` of `stable` in the `.claude/settings.json` example, the `agy` URL `https://github.com/emil-jacero/idea-to-code/tree/stable`, `#main` for testers, the move for a person who added the marketplace before, `agy` 1.5.24 as the checked version, and a Status line that names `CHANGELOG.md` and the releases; verify `python3 -m unittest` passes
- [ ] 3.4 In `docs/reference/setup.md`, name the `stable` branch in the table of install, repo setup and update; verify `python3 -I -B maintainer/check_tree.py` and `python3 -I maintainer/check_page.py` pass

## 4. The repo settings and the first release

- [ ] 4.1 Write a walk-through with the `wizard` skill for the steps of `design.md`, The repo settings, that only the owner can do: the App, its variable and secret, the first `stable` at the head of `main`, the three rulesets and immutable releases; the owner runs it before the pull request merges; verify `gh api repos/emil-jacero/idea-to-code/rulesets` lists the three rulesets, and `git ls-remote origin stable` prints a commit
- [ ] 4.2 After the merge, verify that the release workflow opened a release pull request for 0.2.0, that CI ran on it with no manual start, and that it changes both manifests to `0.2.0` and adds `CHANGELOG.md`
- [ ] 4.3 After the owner merges the release pull request, verify the tag `v0.2.0`, its GitHub release, and `stable` at the commit of `v0.2.0`; verify that `git push origin HEAD:stable` by the owner and `git push origin :refs/tags/v0.2.0` are both refused
- [ ] 4.4 In an empty home folder, install from `emil-jacero/idea-to-code#stable` in Claude Code and from the `/tree/stable` URL in `agy`; verify both list every skill at version 0.2.0, and write the findings of 4.2 to 4.4 to `evidence/04-first-release/README.md` of this change folder
