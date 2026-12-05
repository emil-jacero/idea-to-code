## MODIFIED Requirements

### Requirement: Supported harnesses
The plugin SHALL support Claude Code and the Google Antigravity CLI (`agy`). Each supported harness SHALL install the plugin from the `stable` branch of the GitHub repository and list all of its skills under the names `idea-to-code:<skill>`.

#### Scenario: Install in Claude Code
- **WHEN** a person adds the marketplace `emil-jacero/idea-to-code#stable` and installs `idea-to-code@idea-to-code` in Claude Code
- **THEN** every skill of `skills/` is listed as `/idea-to-code:<skill>`

#### Scenario: Install in Antigravity
- **WHEN** a person runs `agy plugin install https://github.com/emil-jacero/idea-to-code/tree/stable`
- **THEN** `agy plugin list` shows `idea-to-code` as enabled with every skill of `skills/`
- **AND** the `agy` command picker lists each skill as `/idea-to-code:<skill>`

### Requirement: Antigravity manifest
The repository SHALL hold `.antigravity-plugin/plugin.json` beside `.claude-plugin/plugin.json`. Both manifests SHALL hold a `version` that follows the version rule of the `plugin-release` capability. The `name`, `description`, `version`, `author`, `homepage`, `license` and `repository` of the Antigravity manifest SHALL equal those of the Claude Code manifest.

#### Scenario: Strict validation passes
- **WHEN** `agy plugin validate --strict` runs on the repository root
- **THEN** it reports no error and no warning

#### Scenario: Manifests drift apart
- **GIVEN** a commit that changes the `version` of one manifest only
- **WHEN** the tree check runs
- **THEN** the tree check fails and names the field that differs
