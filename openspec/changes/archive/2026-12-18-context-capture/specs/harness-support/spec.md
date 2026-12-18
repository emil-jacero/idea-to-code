## MODIFIED Requirements

### Requirement: The hooks of the plugin are bound to Claude Code
The plugin SHALL ship its hooks for Claude Code only, in a hook config that the Claude Code manifest names. Each hook SHALL run the hook script by its path in the plugin folder. The tree SHALL hold no `hooks.json` at its root and none in a folder `hooks`, so that `agy` loads no hook of the plugin and `agy plugin validate --strict` reports no finding on a hook file.

#### Scenario: The manifest names the hook config
- **WHEN** a person reads `.claude-plugin/plugin.json`
- **THEN** its `hooks` field names a hook config file of the tree, and `.antigravity-plugin/plugin.json` holds no such field

#### Scenario: The hooks of the two texts are in the config
- **WHEN** a person reads the hook config
- **THEN** it holds one hook of the compaction script before a compaction, and one hook at the start of a session with the matcher `compact`
- **AND** each command runs the hook script under the root of the plugin

#### Scenario: The hook of the saved summary is in the config
- **WHEN** a person reads the hook config
- **THEN** it holds one hook after a compaction, and its command runs the hook script under the root of the plugin

#### Scenario: agy finds no hook file
- **WHEN** `agy plugin validate --strict` runs on the repository root
- **THEN** no finding names a hook file
- **AND** the tree holds no `hooks.json` at its root and no `hooks/hooks.json`
