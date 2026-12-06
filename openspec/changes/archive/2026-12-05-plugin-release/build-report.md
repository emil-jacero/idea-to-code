# Build report: plugin-release

Base: main

Branch: `build/plugin-release`, in the worktree `idea-to-code.wt/plugin-release`.

## Slices and commits

- S1, the version rule and check d in CI
  - `aba6aa7` test(maintainer): cover the version rule and check d in ci (tests commit; it also carries the plan edit of the first owner answer below)
  - `502e4c8` feat(maintainer): refuse a version that is not a semver core
- S2, the CI workflow
  - `2225dec` test(ci): cover the ci workflow and links in skills (tests commit; it also carries the plan edit of the second owner answer)
  - `f44cef0` ci: check each change with the maintainer checks and both validators
- S3, the release workflow and the install docs
  - `10d5639` test(release): cover the release workflow and the stable install docs (tests commit)
  - `939d8b4` feat(release)!: release with release-please and install from stable
- Plan edit after the last slice: `0e9ffcc` docs(openspec): move the setup walk-through of plugin-release out of the repo. Its title has 77 characters, over the limit of 72. The flow never amends, so it stays.

The fourth slice of the plan, the repo-settings walk-through, left the plan (owner answer below). The build has three slices.

## Owner answers that changed the plan

Each has a ledger entry in `questions.yaml`.

- The build may not push or merge, so how do the tasks that need a push, a merge or a release go on? Answer: move the live checks out of the build. The CI run on the pull request, the broken-link run and the first release are now the Release acceptance list in `design.md`, Migration Plan. Ledger: q11, which replaces q8.
- A link in `skills/` to a missing file passed every check. What makes CI fail on it? Answer: extend the link rule of check c to every `.md` file under `skills/` (new task 2.3, and the design note The link rule covers skills/). Ledger: q12, which replaces c1.
- Where does the repo-settings walk-through live? Answer: it runs once, outside the repo. It is written with the `wizard` skill in the run folder and never committed, and it is now a step of Release acceptance. Ledger: q13, which replaces q11. My recommendation was to keep it in the repo.
- The test command: `python3 -m unittest`, with the test files `maintainer/test_*.py` (the config names none). The config names no check command.

## Assumptions of the writers

S1:

- What does "`CI` is set" mean? `CI` is present in the environment, with any value. `CI=` and `CI=false` also make check d fail when `agy` is missing.
- Keep the name `SEMVER`? Yes: only the version rule of check b uses it.
- How do the version tests keep the drift rule out? Each version test sets the same bad value in both manifests.
- "Names the manifest and the field": a `FAIL check b` line with `<path>:<line>`, `version` and the bad value.
- The tests add a leading-zero case (`0.01.0`) and a valid case (`0.10.2`) from the design regex.

S2:

- How are workflow files read with no PyYAML? A small YAML reader in `maintainer/test_ci_workflow.py`. It refuses anchors, aliases, tags and quoted scalars over several lines, so the workflows must stay inside that subset.
- A missing `actionlint` or `claude`: the test skips locally and fails under `CI`, as check d does for `agy`. So `ci.yml` installs the tools before `python3 -m unittest`.
- Pins, each checked against GitHub: `actions/checkout` v7.0.1 `3d3c42e5…`, `actions/setup-node` v7.2.0 `8fccf151…`, `actions/create-github-app-token` v3.4.0 `f418cff3…`, `googleapis/release-please-action` v5.0.0 `45996ed1…`; the `agy` 1.5.24 asset SHA-256 `65bbc9ed…`; `actionlint` 1.7.12 SHA-256 `8aca8db9…`; `@anthropic-ai/claude-code` 2.1.337. No pin differed from the research note, so the design note did not change. I checked the two checkout and setup-node SHAs and both asset digests again with `gh api`.
- `actions/setup-node` with Node 24 is in the job, so that the Node runtime of Claude Code does not drift with the runner image.
- The smoke test reads the skill list from the `Skills (N)` line of `claude plugin details`. When that format changes, the list is empty and the step fails.
- `AGY_CLI_DISABLE_AUTO_UPDATE` is not set. The research note leaves its effect open, and a self-updating `agy` can undercut the pin.
- Every check runs: no `if:` and no `continue-on-error` in `ci.yml`. `github.token` is allowed, `secrets.*` is not.
- Out of scope of check c: links to anchors that do not exist in `skills/`, and files that are not Markdown under `skills/`.

S3:

- `create-github-app-token` v3.4.0 marks `app-id` as deprecated in favour of `client-id`, and still accepts it. `release.yml` uses `app-id` with `vars.RELEASE_APP_ID`, as the design names the variable. The release run logs a deprecation warning. A move to `client-id` renames the variable, and that is the owner's choice.
- Job `release` gets `contents: write` and `pull-requests: write`, and job `stable` gets `contents: write` only. Each job makes its own App token, because GitHub drops a job output that holds a secret.
- The `stable` checkout uses `fetch-depth: 0`. A shallow clone refuses even a fast-forward push. A push that is not a fast-forward is still refused: a test against a local origin shows it.
- The `stable` checkout keeps its credentials (`persist-credentials` is not false), so that the push can use the App token.
- `release.yml` runs only on a push to `main`: no `workflow_dispatch`, because no release is made by hand.
- `CHANGELOG.md` is named in backticks with no link, because it does not exist until the first release, and check c would refuse a link to it.
- In the docs, testers use `#main`, and `/tree/main` too.

## Bugs, fix slices and leads

- Bugs fixed: none. Bugs left: none. No fix slice.
- Lead: the plan claimed that check b on `main` refuses no `v0.2.0` and no `1.0`. That was false: check b already refused both, and `0.2.0+build.5` too. Only the pre-release form and a leading zero were new. The tests of those three values are guard tests.

## Disputed tests

None.

## Guard tests

- S1, `test_version_with_v_prefix_is_refused`: A version with a prefix.
- S1, `test_version_with_two_parts_is_refused`: the version rule (`1.0`).
- S1, `test_version_with_build_part_is_refused`: the version rule (no build part).
- S1, `test_core_version_passes_check_b`: the version rule (a valid core version passes).
- S1, `test_one_changed_version_fails_and_names_the_field`: Manifests drift apart.
- S1, `test_no_ci_without_agy_skips_check_d`: check d prints SKIP without `CI`.
- S2: `test_the_rule_finds_an_action_by_tag` and `WorkflowReaderGuard` (test helpers); `ValidSkillLinks.test_tree_as_it_is_passes_check_c` and `test_link_to_a_sibling_file_passes_check_c` (A pull request with a broken skill link).
- S3: `test_each_extra_file_holds_a_version_to_bump` and `test_the_marketplace_file_holds_no_version` (A feature merged), `test_guard_every_skill_is_named_with_the_plugin_prefix` (Install in Claude Code), `test_guard_names_agy_plugin_list` (Install in Antigravity), and two `TheLocalOriginGuard` helper tests.

Each S1 guard had a break check that made it fail.

## Base failures and checkout failures

None. Before the first slice, `python3 -m unittest` passed on the base: 115 tests.

## Failed checks

- S1, red check, round 1: three tests passed and were not marked as guards (`v0.2.0`, `1.0`, `0.2.0+build.5`), because check b already refused those values. A second test writer marked two of them as guards with a break check, and deleted the build-part test.
- S1, red check, round 2: the deleted test left a value of task 1.1 with no test. A third test writer added it back as a guard, with a break check. Round 3 passed.
- No test-lock, test-command or check-command failure.

## Stops

- S2 test writer: a hand-back on the broken skill link (scope). The owner answered, and a fresh test writer went on.
- Before S4: one question on where the walk-through lives. The owner's answer took the slice out of the plan.

## Next, outside the build

The Release acceptance list in `design.md` comes after verify and the result gate. First, the walk-through of The repo settings is written with the `wizard` skill in the run folder. The owner runs it before the merge.

Project rules: defaults

Check command: none

## Fix round

Base: main

Verify pass 1 ran with no verify rules file (by hand). The test command was `python3 -m unittest` (owner answer for this run): 195 tests passed. The config names no check command and no slice check script. The test lock held.

### Findings and routes

- Past commit: all eight commits of the branch end with an AI attribution line, and the commit rules of the repo (the defaults of the commit skill) allow none. One question per commit; the owner answered Keep it as it is for each.
- Past commit: `0e9ffcc` has a title of 77 characters, over the limit of 72. Asked with the attribution line of the same commit; the owner answered Keep it as it is.
- No Fix or Test first finding, so no writer ran and the round has no code commit and no spec edit.

### Leads

- The Status line of `README.md` names version 0.1.0; release-please bumps only the two manifests, so the line goes stale at the first release.
- `README.md` names Claude Code 2.1.331 as the checked version, and CI pins 2.1.337.
- `ci.yml` has an `actions/setup-node` step (Node 24) that the CI steps of the design do not list.
- Check c also checks the anchors of links in `skills/`, and no test covers that; the build report calls it out of scope.
- The version pattern stands three times (`SEMVER`, `EXACT_VERSION`, `SEMVER_CORE`), the manifest paths and the PATH helper twice; `SEMVER` names more than it checks.
- Test modules import shared helpers from other test modules.
- One line of the check b docstring in `check_tree.py` is over 100 characters.
- A `## Text rules` section with an `Attribution:` point would let the repo allow the attribution line that `main` already carries.

### Answers

- Answer: past | 0e9ffccb3958cd803b3e094ca3cc9d66c95e62f7 | keep | title of 77 characters and attribution line | 2026-12-05T11:03Z
- Answer: past | aba6aa74dc3f3874d66c6d41f8a0d1759783d125 | keep | attribution line | 2026-12-05T11:08Z
- Answer: past | 502e4c8373a7f36328ab4167a90bfefc21a70272 | keep | attribution line | 2026-12-05T11:11Z
- Answer: past | 2225decf7ce57978ec62c537c8bb3b4500e4e811 | keep | attribution line | 2026-12-05T13:27Z
- Answer: past | f44cef042cd6adb97066c2ecde70ab9fa701e1d2 | keep | attribution line | 2026-12-05T13:59Z
- Answer: past | 10d5639bc0e0e6a6332f2a9c35b800f23aca3c7d | keep | attribution line | 2026-12-05T14:11Z
- Answer: past | 939d8b46cf55f5f364326d6cd0c512b5747bc307 | keep | attribution line | 2026-12-05T14:17Z
- Answer: past | 3235db85fac88c0ed19963a7d23cbe621c51dbff | keep | attribution line | 2026-12-05T14:25Z
