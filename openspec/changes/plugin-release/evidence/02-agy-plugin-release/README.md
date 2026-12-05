# Testing and releasing an agy plugin from GitHub

Researched 2026-12-04 against `agy` 1.5.24 (`$HOME/.local/bin/agy`, `agy --version` prints
`1.5.24`). Sources are Google's docs at antigravity.google, Google's GitHub repo
`google-antigravity/antigravity-cli`, the official install script, the official manifest JSON
schema, the agy help output, and runs of `agy plugin validate` (read-only). Where a fact comes only
from strings in the agy binary, it says so: such text is Google's but is not documentation.

## Short answer

- agy installs from a GitHub URL with a shallow `git clone`. It records no ref, no source URL and no
  version, and it has no update command in 1.5.24. The manifest `version` is display data plus a
  marketplace listing rule. It is not a SemVer check.
- A `/tree/<ref>/<path>` URL pins a tag for `validate`; for `install` this is not settled locally.
- The official marketplace is curated by Google (`antigravity-plugins-official`,
  `antigravity-plugins-partners`). The entry is a partner intake form, not a self-serve registry.
  Nothing in it asks for GitHub releases or archives.
- `agy` runs headless on a Linux runner. `plugin validate` needs no sign-in. Google ships versioned
  binaries as GitHub release assets with SHA-256 digests. There is no official GitHub Action.
- SemVer 2.0.0 must be checked by the repo itself: `validate --strict` accepts `v1.2.0` and `1.0`.

## 1. Install from a git URL, refs, update, versions

**Install sources.** The docs list three: `<plugin>[@<marketplace>]`, a GitHub URL, and a local
directory. A GitHub URL install is `agy plugin install https://github.com/<owner>/<repo>`. The page
shows no ref, tag or branch syntax.
Source: https://antigravity.google/docs/plugins?tab=cli and
https://antigravity.google/docs/marketplace?tab=cli

**No `--ref` flag and no `@<version>`.** `agy plugin --help` (1.5.24) prints, in full for install:

```text
  install <target>       Install a plugin (supports plugin[@marketplace])
```

The `@` suffix names a marketplace, not a version. The binary's own error text says the same:
`install target must be a directory or <plugin>@<marketplace>: %s` (strings of the agy binary).
`agy plugin install --help` does not print help: it treats `--help` as the target and prints
`Error: install target must be a directory: --help`.

**What an install leaves on disk.** The installed copy of this repo is a shallow clone of the
default branch with `.git` kept:

```text
$ git -C $HOME/.gemini/config/plugins/idea-to-code remote -v
origin  https://github.com/emil-jacero/idea-to-code.git (fetch)
$ git -C $HOME/.gemini/config/plugins/idea-to-code rev-parse --is-shallow-repository
true
```

`$HOME/.gemini/config/import_manifest.json` records only
`{"name": "idea-to-code", "source": "antigravity", "importedAt": "2026-12-02T14:01:23Z", "components": ["skills"]}`:
no URL, no ref, no version. `agy plugin list --json` reports `"version": "0.1.0"`, read from the
manifest. The docs give the staging path as `$HOME/.gemini/config/plugins/<plugin_name>/`
(https://antigravity.google/docs/plugins?tab=cli).

**Pinning a tag with `/tree/<ref>/<path>`.** `agy plugin validate --help` documents
`https://github.com/<owner>/<repo>/tree/<branch>/<path>`. Runs show that the `<branch>` part goes to
`git clone --branch`, so a tag works:

```text
$ agy plugin validate --json https://github.com/appshapes/brigade/tree/v0.62.0/antigravity/brigade
  -> "name": "brigade", passes (the manifest at tag v0.62.0 holds "version": "0.62.0")
$ agy plugin validate https://github.com/appshapes/brigade/tree/main/antigravity/brigade
  ✗ .: can't clone https://github.com/appshapes/brigade.git: git clone failed: exit status 128,
    output: ... fatal: Remote branch main not found in upstream origin
```

The second error text is git's `--branch` error. It also shows that `git` must be on the PATH.
Whether `agy plugin install` accepts the same `/tree/<tag>` form: **not settled**. Installs were out
of scope. A third-party plugin's update skill installs that way
(https://www.skillsdirectory.com/skills/appshapes-update-b01cf979), and the binary holds
`failed to parse GitHub URL` and `invalid subpath %q in repository` beside the install messages, but
neither was run.

**Update command.** There is none in 1.5.24. `agy plugin --help` lists `list, import, install,
uninstall, enable, disable, validate, link, help`, and `agy plugin update --help` prints
`Error: unknown command: update`. The 1.5.24 changelog (`agy changelog`) adds no plugin update
command. `agy update` exists, but it updates the CLI itself (`update  Update CLI` in `agy --help`).
The docs name no CLI update path for GitHub installs. They say only that "Plugins installed in the
Antigravity App are automatically updated" (https://antigravity.google/docs/plugins?tab=cli).

**Reinstall.** The binary holds `Installed plugin %q from %q, replacing the %q plugin that was
already installed%s.` and `already installed in the folder %q. Uninstall it first, then install %q
again.` So a second install of the same source may replace in place, but a clash asks for an
uninstall first. Which case applies to a second `install` of this repo URL: **not settled**. The
README's uninstall-then-install path is the safe one.

**How a new version is detected.** For marketplace listings the docs say: "Increment on every
release so installed clients detect updates" (https://antigravity.google/docs/build-plugins). For a
GitHub URL install nothing is tracked (see the import manifest above), so there is no detection: the
user reinstalls, and gets the default branch head unless a ref is given. Whether marketplace update
detection compares the `version` string or the commit: **not settled**.

**SemVer and pre-release.** The official schema says of `version`: "Version shown with the plugin.
Any string is accepted." (https://antigravity.google/schemas/v1/plugin.json). The build guide says
"Semantic Versioning recommended" (https://antigravity.google/docs/build-plugins). The validator's
only rule is the marketplace listing rule. Runs on scratch copies (`agy plugin validate --strict`):

| `version` | Result |
| --- | --- |
| `1.2.0-rc.1` | passes |
| `1.2.0+build.5` | passes |
| `v1.2.0` | passes (not SemVer) |
| `1.0` | passes (not SemVer) |
| `1.2.` | warning: `the plugin marketplace in Antigravity doesn't list a plugin with this version. Use letters, digits, ".", "_", "+" and "-", starting with a letter or digit and not ending with "."` |
| `-1` | same warning |
| absent | warning: `no version: the plugin marketplace in Antigravity doesn't list a plugin without one. Add a "version", such as "1.0.0"` |

With `--strict` each warning fails (`Error: validation failed in strict mode: 1 warning`). The
binary links two SemVer libraries (`golang/go_mod/semver` with `comparePrerelease`,
`golang/semver2/semver`), so pre-release ordering exists somewhere in the code. Whether plugin
updates use it: **not settled**.

## 2. Official registry or marketplace

- Antigravity has a curated Marketplace. Catalog names are `antigravity-plugins-official` (Google
  plugins, the default for a bare name) and `antigravity-plugins-partners`. "Marketplace installs
  require an active `agy` sign-in session."
  (https://antigravity.google/docs/marketplace?tab=cli, https://antigravity.google/docs/plugins?tab=cli)
- Getting listed: "submit it through the Antigravity Marketplace partner intake form"
  (https://forms.gle/2EX5RFYPoJe1UgxR9). Prerequisites: `agy plugin validate` with no errors and no
  unresolved warnings, a complete `plugin.json`, a `README.md` and a bundled logo. Listing fields:
  `name` (lowercase kebab-case), `displayName`, `description` (120 to 160 characters recommended),
  `version`, `logo` (square, at least 128x128 px, about 10% transparent padding), `author`.
  (https://antigravity.google/docs/build-plugins)
- The review process and its timeline: **not settled** (not on the page).
- The docs ask for no GitHub releases, tags or archives. Distribution is "from a GitHub repository"
  with no ref detail (https://antigravity.google/docs/build-plugins). `agy plugin validate` also
  takes a `.zip` and a `marketplace.json` (`agy plugin validate --help`), and `agy plugin link <mp>
  <target>` "Generate[s] link to a marketplace" (`agy plugin --help`). The format of a self-hosted
  `marketplace.json` and whether `install` reads one: **not settled**.
- An "Open in Antigravity" deep link has the form
  `antigravity://plugin/<plugin-name>?marketplace=antigravity-plugins-partners`; it works only for a
  listed plugin (https://antigravity.google/docs/build-plugins).

## 3. agy in GitHub Actions

**Install methods.**

- Script: `curl -fsSL https://antigravity.google/cli/install.sh | bash`
  (README of https://github.com/google-antigravity/antigravity-cli). The script (read, not run)
  supports Linux and macOS on amd64 and arm64, glibc and musl. It reads
  `https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/<platform>.json`
  (for `linux_amd64`: `"version": "1.5.24"`, a tarball URL and a `sha512`), checks the SHA-512 and
  writes `$HOME/.local/bin/agy`. Its only flags are `-d|--dir` and `-h|--help`. It always installs the
  latest version: a versioned manifest path such as `.../manifests/1.5.24/linux_amd64.json` returns
  404.
- GitHub releases: `google-antigravity/antigravity-cli` publishes each version as a release with
  `agy_cli_linux_x64.tar.gz`, `agy_cli_linux_arm64.tar.gz`, musl variants, macOS and Windows assets
  (`gh api repos/google-antigravity/antigravity-cli/releases`). Release 1.5.24
  (https://github.com/google-antigravity/antigravity-cli/releases/tag/1.5.24) gives
  `agy_cli_linux_x64.tar.gz` the digest
  `sha256:65bbc9ed7e880eece4a7ff8a81c16fd7f469010384080708a531cf3f1fe1520e`. The tarball holds one
  file, `antigravity`. Its SHA-256 (`4ac9bb6e...29b9`) equals that of the local
  `$HOME/.local/bin/agy`, so the release asset is the same binary. This is the only way found to
  pin a version and check a digest that GitHub records.
- Snap (`sudo snap install antigravity-cli`) appears only in search results:
  **not settled** as official. No npm package was found.

**No sign-in needed for validate.** Run with an empty home and a bare environment:

```text
$ env -i PATH=/usr/bin:/bin HOME=<empty dir> agy plugin validate --strict --json <repo>
  -> the normal report (16 skills, one logo note), exit 0
```

The only file it wrote was an empty `$HOME/.gemini/config/` folder. A GitHub URL target also validates
(`agy plugin validate --strict https://github.com/emil-jacero/idea-to-code` passes). For model use,
the docs say an API key "suits headless and CI runs" (`GEMINI_API_KEY` with
`"modelProvider": "gemini"`, or `AGY_ADC_AUTH=true`), but validate needs neither
(https://antigravity.google/docs/install?tab=cli).

**Auto-update.** The binary holds the variable name `AGY_CLI_DISABLE_AUTO_UPDATE` (binary strings
only). Whether `plugin validate` ever self-updates, and the variable's exact semantics: **not
settled**.

**GitHub Action.** None official found. Google's repo `google-antigravity` has only
`antigravity-cli` and `antigravity-sdk-python`
(`gh api orgs/google-antigravity/repos`), and its `.github/` holds only `ISSUE_TEMPLATE`. GitHub's
own gh-aw has an `agy` engine (https://github.github.com/gh-aw/engines/agy/), which runs the agent
and is not a validate step.

**Not checked.** Running the downloaded release binary was refused by the session's permission
classifier. That it is byte-identical to the local `agy` covers the gap.

## 4. Manifest schema and what `validate --strict` checks

**Schema** (https://antigravity.google/schemas/v1/plugin.json): `required: ["name"]`,
`additionalProperties: false`. Properties: `$schema`, `name` (pattern `^[a-zA-Z0-9_-]+$`; the build
guide wants lowercase kebab-case), `displayName`/`display_name`, `description`, `version` (any
string), `disabled`, `logo` (relative .png, .svg, .jpg, .jpeg, .webp inside the plugin, or an https
URL on a Google domain), `suggestedPrompts` (max 3), `skills`, `author` (string or
`{name, email, url}`), `homepage`, `repository` (string), `license`, `keywords`, `extensions`, and
deprecated `source`/`sourcePath`.

**Location.** `.antigravity-plugin/plugin.json` takes precedence over a root `plugin.json`
(https://antigravity.google/docs/build-plugins).

**Validate.** "Checks a plugin the way the plugin loader reads it, and reports the files and fields
that the loader skips or ignores." Findings are errors (the loader skips a file or the plugin),
warnings (a field or file is ignored or falls back to a default, "or the plugin marketplace in
Antigravity can't build or list the plugin") and notes. "Exits non-zero if there are errors, or
warnings with --strict." Targets: a directory, a `plugin.json`, a `.zip` file or URL, a GitHub URL,
or a `marketplace.json`. (`agy plugin validate --help`.) The docs add that it checks component
frontmatter, MCP server and hook configurations and logo paths, and that `--json` "outputs
machine-readable findings for CI" (https://antigravity.google/docs/plugins?tab=cli). 1.5.23 added
Agent Plugins 1.1.0 manifests (`agy changelog`); this repo reports `"agentPluginsSpec": false`.

**This repo today.** `agy plugin validate --strict .` passes with one note:
`no logo: the plugin shows a generic icon`. The manifest has `name`, `description`, `author`,
`homepage`, `repository`, `license` and `version: "0.1.0"`; it has no `displayName` and no `logo`.
Its description is about 340 characters.

## Incident during research

`agy plugin uninstall --help` is not a help command: it printed `Uninstalled plugin "--help"`.
No plugin has that name. `agy plugin list` afterwards still shows `idea-to-code (enabled, 0.1.0)`.

## Recommendation for this repo

1. **Release as SemVer git tags plus a GitHub release**, with `version` in both manifests bumped in
   the same commit. Tag `vX.Y.Z` and keep `X.Y.Z` (no `v`) in `version`. agy does not read the tag,
   but a tag gives users a pin via `/tree/vX.Y.Z` and a changelog anchor.
2. **Check SemVer 2.0.0 yourself in CI.** `validate --strict` passes `v1.2.0` and `1.0`. Add a
   regex check on both manifests with the official SemVer 2.0.0 regex, a check that both versions
   are equal, and, on a tag push, a check that the tag equals `v` plus `version`.
3. **Run `agy plugin validate --strict --json` in CI** on `ubuntu-latest`: download a pinned release
   asset with
   `gh release download <ver> -R google-antigravity/antigravity-cli -p agy_cli_linux_x64.tar.gz`,
   check the SHA-256 against the digest the release API reports, extract `antigravity`, and run it.
   No secrets or sign-in are needed. Bump the pin on purpose; do not pipe `install.sh` (it always
   takes the latest). Make the maintainer check fail, not SKIP, when CI sets a flag, so CI cannot
   pass by accident without agy.
4. **Keep the README's update text as uninstall, then install**, and change "1.5.21" to the version
   checked (1.5.24 also has no update command). Offer a pinned install as
   `.../tree/vX.Y.Z` only after one manual run of `agy plugin install` with that form succeeds.
5. **Leave the marketplace out for now.** It is a partner intake form, and it would need
   `displayName`, a logo and a 120 to 160 character description. A logo would also clear the one
   note.
