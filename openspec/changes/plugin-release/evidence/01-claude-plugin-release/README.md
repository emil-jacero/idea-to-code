# CI test and release for a self-hosted Claude Code plugin marketplace

Research date: 2026-12-04. Local tool: `claude --version` printed `2.1.337 (Claude Code)`.
Repo: emil-jacero/idea-to-code, a skills-only plugin whose own repo is the marketplace
(`.claude-plugin/marketplace.json`, entry `"source": "./"`, no `version` on the entry;
`.claude-plugin/plugin.json` has `"version": "0.1.0"`).

Doc sources were read as Markdown from `https://code.claude.com/docs/en/<page>.md` (the index at
`https://code.claude.com/docs/llms.txt` lists them). Short names used below:

- LOADING = https://code.claude.com/docs/en/plugins/loading.md
- HOST = https://code.claude.com/docs/en/plugins/host-marketplace.md
- PUBLISH = https://code.claude.com/docs/en/plugins/publish.md
- MKTREF = https://code.claude.com/docs/en/plugins/marketplace-reference.md
- MANIFEST = https://code.claude.com/docs/en/plugins/manifest-reference.md
- DEPS = https://code.claude.com/docs/en/plugins/dependencies.md
- CLIREF = https://code.claude.com/docs/en/plugins/cli-reference.md
- EVALS = https://code.claude.com/docs/en/plugin-evals.md

Local experiments that changed files ran in a throwaway clone in the session scratchpad, never in
the repo.

## 1. How Claude Code decides that an update exists

### The computed version

- Claude Code computes a version for each installed plugin and uses it to detect an update; update
  and auto-update "don't replace the cached copy when it matches what `installed_plugins.json`
  records". The version also names the cache directory. (LOADING, "Versions and updates")
- Order, for every source type except `command`: (1) `version` in `plugin.json`, (2) `version` in
  the marketplace entry, (3) else from the source type. For a "Relative path inside a Git-hosted
  marketplace" (our `"./"`) the fallback is "The commit SHA of the installed directory"; for
  `github`/`url`/`git-subdir` it is the 12-char commit SHA. (LOADING, "How Claude Code computes the
  version")
- "Users get a new copy only when the plugin's computed version differs from the one they have."
  (HOST, "Release a new version")
- Not bumped: "If you set `"version": "1.0.0"` and push new commits without changing it, users don't
  receive them." `claude plugin update` then prints `<name> is already at the latest version
  (1.0.0).` (HOST; PUBLISH step 2)
- Two valid policies: bump `version` on each release, or omit `version` in both files so users track
  commits. "Don't set `version` in both `plugin.json` and the marketplace entry"; `plugin.json`
  wins silently. (HOST, "Release a new version")
- Verified locally (scratch clone, entry `version` 0.1.0, plugin.json 0.2.0-rc.1+build.5):
  `claude plugin validate --strict .` printed
  `plugins[0].version: Entry declares version "0.1.0" but .claude-plugin/plugin.json says
  "0.2.0-rc.1+build.5". At install time, plugin.json wins (calculatePluginVersion precedence) ...`
  and `✘ Validation failed (--strict treats warnings as errors)`.
- Auto-update is off by default for a third-party marketplace and `marketplace.json` has no field to
  turn it on; users run `/plugin marketplace update <name>` or `claude plugin update
  <plugin>@<name>`. (HOST, "Turn on auto-update"; PUBLISH "Ship updates to users")
- A marketplace added from a local path loads the plugin in place: "It loads your current files at
  every session start, whatever its version string says." (HOST) Confirmed locally: after
  `claude plugin marketplace add <repo>` in a clean HOME, `claude plugin
  list --json` showed `"readFromFolder": "<repo>"`.

### Pinning a ref, SHA or tag

- Plugin entry sources `github`, `url`, `git-subdir` take `ref` (branch or tag) and `sha` (full
  40-char lowercase SHA); with both, Claude Code checks out `sha`. (MKTREF, "Plugin sources")
- A relative-path entry such as `"./"` has no `ref`/`sha` field: it resolves inside the marketplace
  checkout (MKTREF, table row "Relative path"). So for this repo the pin lives on the marketplace,
  not the entry: users add `owner/repo#<ref>` ("To pin a branch or tag of a GitHub or git-URL
  marketplace, tell users to append `#<ref>`", HOST). A marketplace `ref` may also be a full commit
  SHA from v2.1.324. (MKTREF, marketplace sources `ref`)
- Release channels: two marketplaces with different `name` values whose entries point at different
  refs. "a ref that moves without a version change leaves users on the cached copy." (HOST, "Run
  release channels")
- Inference, `not settled` by test: because the entry is `"./"` and users add the repo at its default
  branch, a user who installs between releases gets main HEAD content under the last released
  version string (for example unreleased skills labelled 0.1.0). Existing users stay on their cached
  copy until the next bump. The docs state the existing-user half; the new-install half follows from
  "Relative path ... resolves inside the marketplace" and was not tested against GitHub.

### Pre-release and build metadata

- `version` is "A version string, not checked against semver." (MANIFEST, `version`)
- Verified locally: plugin.json `0.2.0-rc.1+build.5` passes `claude plugin validate --strict` and
  `claude plugin tag --dry-run` prints `Tag: idea-to-code--v0.2.0-rc.1+build.5`. Even `"banana"`
  passed `--strict`. A missing `version` is a warning (`No version specified. Consider adding a
  version following semver`), so `--strict` fails on it.
- Update detection is by difference, not by SemVer order (HOST: "differs"). So a pre-release pushed
  to the branch users track reaches every user who updates; there is no "stable only" filter on that
  path. Whether a lower version (rollback) is applied as an update is `not settled` (docs say
  "differs", which implies yes; not tested).
- SemVer ordering is used only where tags are resolved: dependency ranges use node-semver and "A
  range doesn't match pre-release versions such as `2.0.0-beta.1` unless you opt in" (DEPS); the
  `engines` fallback "skips pre-release versions" among the five highest tags (PUBLISH, "Offer an
  earlier compatible release"). Build metadata in tags is accepted by `claude plugin tag`; how
  node-semver ranges treat it (ignored, per SemVer item 10) is `not settled` for Claude Code itself.

### Release tags

- Convention: `<plugin-name>--v<version>`, matching `plugin.json` at that commit. For a relative-path
  entry the marketplace repo holds the tags. Needed when other plugins declare a version range on
  yours or for the `engines` fallback. (DEPS, "Tag plugin releases for version resolution"; PUBLISH,
  "Tag a release")
- `claude plugin tag [path] [--push] [--dry-run] [-m msg]` creates an annotated tag after checking
  that plugin.json and the enclosing marketplace entry agree; refuses on a dirty tree or an existing
  tag (`-f` skips both). Local `claude plugin tag --help` and CLIREF "plugin tag". Local run on the
  repo: `claude plugin tag --dry-run .` printed `Tag: idea-to-code--v0.1.0` and the `git tag -a
  idea-to-code--v0.1.0 -m "idea-to-code 0.1.0"` command. With a mismatched entry version it printed
  `✘ Version mismatch: ... before tagging.`
- Docs warn: "If you force-move a tag to a different commit, the next install fetches that commit's
  content" (DEPS). Tags must never move.

## 2. Validation and test commands for CI

Local `claude plugin --help` lists: `validate`, `eval`, `tag`, `test` ("Run a mod's tests"),
`details`, `marketplace add|list|remove|update`, `install`, `list`, `update`.

| Command | What it checks | Needs a model credential |
| --- | --- | --- |
| `claude plugin validate --strict .` | marketplace.json, plugin.json and all skills/agents/commands when the folder holds both manifests (v2.1.289+); exit 0 pass, 1 fail, 2 validator error; `--json` report | No. Ran with `env -i PATH=$PATH HOME=<empty dir>`: exit 0 |
| `claude plugin validate --profile directory --strict .` | also the Anthropic directory submission checks | No. On this repo it fails only on `ICON_MISSING` (exit 1) |
| `claude plugin tag --dry-run .` | version agreement plugin.json vs marketplace entry, computes tag name | No. Ran in clean HOME |
| `claude plugin marketplace add <path>` + `claude plugin install idea-to-code@idea-to-code` + `claude plugin details idea-to-code@idea-to-code` | install smoke test; lists 16 skills and "Always-on: ~925 tok" | No. Ran in clean HOME, both exit 0 |
| `claude plugin eval . --trust-plugin --json r.json --threshold ... --model ... --judge-model ... --no-publish --max-cost-usd N` | behavioural eval cases under `evals/` | Yes. "a CI runner needs a Claude Code install and credentials in the environment such as `ANTHROPIC_API_KEY`" (EVALS, "Run evals in CI"); every run is a paid model call (EVALS intro). Exit 2 on cost ceiling or rejected credential |

- PUBLISH step 3: "In CI: keep `--strict`, which also fails the run with exit code 1 on warnings such
  as an unknown manifest field or a missing `version`."
- `validate` reads nothing over the network in these runs (`Hosts not read for: skills (16)` is a
  report of what the plugin could reach, not a fetch). Clean-HOME exit 0 is the evidence.
- Installing the CLI in CI: npm package `@anthropic-ai/claude-code` is at 2.1.337
  (`npm view @anthropic-ai/claude-code version`). anthropics/claude-plugins-official installs it with
  `npm install -g --include=optional @anthropic-ai/claude-code@latest` with a retry loop
  (`.github/workflows/validate-plugins.yml`); the community bump action README says of
  `claude-cli-version`: "**pin in your workflow**". Pin an exact version.
- anthropics/claude-code-action (latest release `v1`) is "A general-purpose Claude Code action for
  GitHub PRs and issues" (https://github.com/anthropics/claude-code-action). Its `action.yml` has
  `plugins` and `plugin_marketplaces` inputs and needs `anthropic_api_key`, an OAuth token or a
  cloud provider. It is not a validation or release tool; relevant only if evals or AI review run in
  CI. anthropics/claude-code `CLAUDE.md` ("Security hardening for GitHub Actions") requires jobs that
  call Claude to run on an egress-firewall runner with `--permission-mode auto` and minimal
  `permissions:`.

## 3. How Anthropic's marketplaces run CI and releases

Read with `gh api repos/<repo>/contents/.github/workflows/...`:

- anthropics/claude-plugins-official workflows: `validate-plugins.yml`, `scan-plugins.yml`,
  `check-mcp-urls.yml`, `validate-licenses.yml`, `bump-plugin-shas.yml`, `revert-failed-bumps.yml`,
  `close-external-prs.yml`. No release-please, no tags, no GitHub releases on the repo
  (`gh api .../tags` and `.../releases` returned nothing).
- `validate-plugins.yml`: on `pull_request`, `push` to main and `workflow_dispatch`;
  `permissions: contents: read`; installs Claude Code; validates plugin folders and the frontmatter
  of skills/agents/commands; validates `marketplace.json` with
  `anthropics/claude-plugins-community/.github/actions/validate-plugins@<sha>`. Comment: "`validate`
  is a required status check on main, so this has no path filter: a filtered-out run never reports,
  and the PR then waits for it forever." Third-party actions are SHA-pinned (`setup-bun@0c50...`,
  community action `@24479d5...`), but `actions/checkout@v4` is by tag.
- Of 316 entries in its marketplace.json: 161 `url`, 99 `git-subdir`, 55 relative path, 1 `command`;
  only 14 set `version`. External entries pin `ref` + `sha` (for example
  `{"source":"git-subdir", ..., "ref":"v1.5.5","sha":"faf53053..."}`).
- `bump-plugin-shas.yml` (nightly): moves each external `sha` to upstream HEAD after running
  `claude plugin validate` at the new SHA, one PR per plugin. Entries in `.github/bump-tracking.json`
  `releases-only` (for example `chrome-devtools-mcp`) bump to "the commit the latest published GitHub
  release's tag currently points at (`releases/latest` : non-draft/non-prerelease only ...)"
  (community action README). Relevance: if this plugin is ever listed there, publishing GitHub
  releases (not pre-releases) is what moves its pin under `releases-only`.
- The bump workflow uses `GITHUB_TOKEN` and then dispatches the required checks with
  `gh workflow run ... --ref <branch>`, because "PRs opened with GITHUB_TOKEN don't trigger
  on:pull_request workflows".
- anthropics/claude-code: `mod-tests.yml` and `workflow-hardening.yml` pin
  `actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4`, `permissions: contents: read`,
  `persist-credentials: false`.
- Community example with release-please on a Claude plugin: ChromeDevTools/chrome-devtools-mcp
  `release-please-config.json` bumps `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`
  and other agents' manifests (`.cursor-plugin/plugin.json`, `.codex-plugin/plugin.json`,
  `gemini-extension.json`) with `{"type":"json","path":...,"jsonpath":"version"}`; its workflow runs
  `googleapis/release-please-action@v5` with a bot token (`secrets.BROWSER_AUTOMATION_BOT_TOKEN`).
  It is in the official `releases-only` list.

No Anthropic source prescribes a release tool. `not settled`: an official recommended GitHub
Actions release workflow for plugins (none found in docs or repos).

## 4. Release tooling

### release-please (latest v17.12.0, action v5.0.0 at `45996ed1f6d02564a971a2fa1b5860e934307cf7`)

- Manifest mode: `release-please-config.json` + `.release-please-manifest.json`
  (https://github.com/googleapis/release-please/blob/main/docs/manifest-releaser.md).
- Extra JSON files: `{"type":"json","path":"...","jsonpath":"$.version"}`
  (docs/customizing.md, "Updating arbitrary JSON files"). Source `src/updaters/generic-json.ts`
  replaces only an existing string that matches the version regex; otherwise it logs "No version
  found ... Skipping." So the marketplace entry (no `version`) stays untouched, which is what the
  Claude docs want, and a forgotten file fails silently: keep a CI equality check.
- `release-type: simple`: `src/strategies/simple.ts` writes CHANGELOG.md and updates `version.txt`
  with `createIfMissing: false`, so no version.txt is needed.
- Pre-1.0 (`src/versioning-strategies/default.ts`, `determineReleaseType`): breaking →
  major unless `version.isPreMajor && bumpMinorPreMajor`; feat → minor unless
  `isPreMajor && bumpPatchForMinorPreMajor`; else patch. So at 0.1.0: `feat!` → **1.0.0** by
  default, **0.2.0** with `"bump-minor-pre-major": true`; `feat` → 0.2.0, or 0.1.1 with
  `bump-patch-for-minor-pre-major`. A `Release-As: x.y.z` footer forces a version.
- Pre-releases: `versioning: "prerelease"` with `"prerelease": true` and `"prerelease-type"`
  (manifest-releaser.md). Note the Claude-side caveat in section 1: pre-releases on main reach users.
- Tag names: `src/util/tag-name.ts` builds `${component}${separator}${v}${version}` (default
  separator `-`, so `idea-to-code-v0.2.0`; or `v0.2.0` with `include-component-in-tag: false`).
  Its parser is `/^((?<component>.*)(?<separator>[^a-zA-Z0-9]))?(?<v>v)?(?<version>\d+\.\d+\.\d+.*)$/`,
  a one-char separator. Replicated in Python: `idea-to-code--v0.2.0` parses as component
  `idea-to-code-`. `tagMatchesConfig` in `src/manifest.ts` compares components exactly, so
  `"tag-separator": "--"` would likely make release-please lose its previous release. `not settled`
  by a real run. Safe route: let release-please make its own tag and create the Claude
  `idea-to-code--v<version>` tag in a follow-up step with `claude plugin tag --push`.
- Tokens: action README: "all resources created by `release-please` (release tag or release pull
  request) will not trigger future GitHub actions workflows"; permissions `contents: write`,
  `issues: write`, `pull-requests: write`. Outputs `release_created`, `tag_name`, `version`.

### semantic-release (latest v26.0.1)

- FAQ: starting below 1.0.0 is "not supported by semantic-release"; for unstable projects "we
  recommend publishing pre-releases" (https://semantic-release.gitbook.io/semantic-release/support/faq).
- `@semantic-release/commit-analyzer` default rules map breaking to `major`
  (`lib/default-release-rules.js`); no pre-major mode. So `feat!` at 0.1.0 → 1.0.0.
- Writing the new version into plugin.json needs a release commit via `@semantic-release/git`, whose
  README warns "You likely _do not_ need this plugin" and recommends against commits during release.
  That commit goes straight to the release branch, which conflicts with a PR-only `main`.
- Fit: poor here (JSON manifests must hold the version in git, pre-1.0 is unsupported).

### SemVer 2.0.0 (https://semver.org/spec/v2.0.0.html)

- Item 4: "Major version zero (0.y.z) is for initial development. Anything MAY change at any time."
  So `bump-minor-pre-major` (breaking → minor while 0.x) is SemVer-conformant; so is jumping to 1.0.0.
- Item 9: pre-releases have lower precedence than the normal version. Item 10: "Build metadata MUST
  be ignored when determining version precedence." FAQ: start at 0.1.0; "If your software is being
  used in production, it should probably already be 1.0.0."
- Claude Code accepts any string; SemVer conformance is the release tool's job plus a CI check.

## 5. Supply-chain hygiene

- Pin actions to full commit SHAs: "Pin references to actions to a commit SHA in your workflow
  files", and verify the SHA is from the action's repo, not a fork. GitHub now also offers workflow
  dependency lockfiles that record every action commit including transitive ones and "supersedes SHA
  pinning for repositories that adopt it" (https://docs.github.com/en/actions/reference/security/secure-use;
  lockfile page linked there, details `not settled`).
- Least privilege: "make sure that the `GITHUB_TOKEN` is granted the minimum required permissions";
  default read-only, raise per job (same page). Pattern from Anthropic repos: top-level
  `permissions: contents: read`, `persist-credentials: false` on checkout.
- Current SHAs resolved with `gh api repos/<o>/<r>/git/ref/tags/<tag>`:
  `actions/checkout` v7.0.1 `3d3c42e5aac5ba805825da76410c181273ba90b1`;
  `actions/setup-node` v7.2.0 `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`;
  `actions/create-github-app-token` v3.4.0 `f418cff399f7aef4c2f0ad47e25ca7a6abbdd6fc`;
  `googleapis/release-please-action` v5.0.0 `45996ed1f6d02564a971a2fa1b5860e934307cf7`.
  (All lightweight refs to commits. Re-resolve at implementation time.)
- GITHUB_TOKEN vs App token: events by `GITHUB_TOKEN` "will not create a new workflow run", except
  `workflow_dispatch`/`repository_dispatch`, and `pull_request` `opened`/`synchronize`/`reopened`
  runs that "require approval before they start"; to trigger workflows "use a GitHub App installation
  access token or a personal access token instead"
  (https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow).
  A GitHub App token via `actions/create-github-app-token` is short-lived and repo-scoped; the
  alternatives are a PAT (long-lived, user-bound) or Anthropic's dispatch trick.
- Immutable releases: "Git tags cannot be moved", the tag "cannot be changed, and cannot be deleted
  while the release exists", assets cannot be modified; create as draft, attach assets, then publish
  (https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/immutable-releases).
  Caveat from release-please manifest-releaser.md: with `draft: true` GitHub creates the tag lazily
  and release-please may not find the previous release unless `force-tag-creation: true`.
- Tag rulesets: rules "Restrict creations", "Restrict updates", "Restrict deletions", "Block force
  pushes" can target tags
  (https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).
  Current state: `gh api repos/emil-jacero/idea-to-code/rulesets` returned `[]`; repo is public,
  default branch `main`, squash merge allowed.

## Recommendation for this repo

1. Keep `version` in `.claude-plugin/plugin.json` and `.antigravity-plugin/plugin.json` only; never
   add it to the marketplace entry. Bumping per release is the only way existing users see updates.
2. CI workflow (`pull_request` and `push` to main, no path filter, `permissions: contents: read`,
   SHA-pinned actions, pinned `@anthropic-ai/claude-code@<exact>`): run `python3 -I -B
   maintainer/check_tree.py`, `python3 -m unittest`, `claude plugin validate --strict .`,
   `claude plugin tag --dry-run .` (version agreement), a clean-HOME `marketplace add ./` +
   `install` smoke test, and a small check that both plugin.json files have the same `version` and
   that it matches `.release-please-manifest.json` and a SemVer 2.0.0 regex. No API key needed.
   Add `--profile directory` only after adding an icon. Keep `claude plugin eval` out of PR CI (paid,
   needs a key); run it manually or on a schedule if evals are written.
3. Release with release-please manifest mode: `release-type: simple`, package `"."`,
   `extra-files` for both plugin.json files at `$.version`, `bump-minor-pre-major: true` (so `feat!`
   gives 0.2.0, not 1.0.0, while in 0.x; drop it at the deliberate 1.0.0 cut, or use `Release-As`).
   Keep release-please's default tag (`idea-to-code-v0.2.0` or `v0.2.0`); after `release_created`,
   run `claude plugin tag --push` to add `idea-to-code--v0.2.0`. Do not set `tag-separator: "--"`.
4. Run release-please with a GitHub App token (`actions/create-github-app-token`) so the release PR
   gets CI and can pass required checks; the job needs `contents: write`, `pull-requests: write`.
5. Turn on immutable releases and a tag ruleset (restrict updates and deletions on all tags; restrict
   creation to the App). Make the CI job a required check on `main`.
6. Decide on unreleased content: with `"./"` on main, new installs get main HEAD between releases.
   If that matters, keep main always releasable, or publish a `stable` branch/ref that the release
   job advances and tell users to add `emil-jacero/idea-to-code#stable`. Avoid shipping pre-releases
   on main: Claude Code does not hold users back from them.
