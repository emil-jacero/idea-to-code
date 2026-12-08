# harness-support Specification

## Purpose

Defines which agent harnesses the idea-to-code plugin supports, and what the skill text, the manifests, the checks and the docs hold so that the flow runs the same in each supported harness.

## Requirements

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

### Requirement: Step command input without substitution
A step command SHALL read its input from the text the person typed after the command. It SHALL NOT depend on a harness filling in a placeholder such as `$ARGUMENTS`.

#### Scenario: Change named after the command
- **WHEN** a person types `/idea-to-code:build my-change` in either harness
- **THEN** the build uses the change `my-change`

#### Scenario: No text after the command
- **WHEN** a person types `/idea-to-code:build` with no text after it
- **THEN** the build selects the change by the skill's fallback rules, as it does today

### Requirement: Harness-neutral tool names
The skill text SHALL name a harness mechanism by its role: a fresh sub-agent with a clean context, loading a skill, a question dialog. Where the text names a tool, it SHALL name the tool of each supported harness, in parentheses.

#### Scenario: Tree check finds a lone harness tool name
- **GIVEN** a skill that names `AskUserQuestion`, the Agent tool or the Skill tool without the matching `agy` tool beside it
- **WHEN** the tree check runs
- **THEN** the tree check fails and names the file and the line

### Requirement: Pinned OpenSpec on the PATH without a hook
The flow SHALL name direnv (an `.envrc` with `PATH_add`) as the way a repo puts its pinned OpenSpec on the PATH. The flow SHALL NOT require a session-start hook in any harness. The version check SHALL stay in the repo's check command.

#### Scenario: Session started from a direnv shell
- **GIVEN** a repo whose `.envrc` adds its pinned OpenSpec to the PATH, and `direnv allow` has run
- **WHEN** a person starts Claude Code or `agy` from a shell in that repo
- **THEN** `openspec --version` in a shell call of the session prints the pinned version

#### Scenario: Wrong version installed
- **WHEN** the installed OpenSpec is not the pin and the repo's check command runs
- **THEN** the check command fails and names both versions

### Requirement: Setup docs cover each harness
`README.md` and `docs/reference/setup.md` SHALL describe the install, the repo setup and the update of the plugin for each supported harness. Where a step differs between harnesses, the docs SHALL name the step for each one.

#### Scenario: A person on agy follows the README
- **WHEN** a person who uses only `agy` follows the README from a fresh clone of a repo
- **THEN** they reach a working `/idea-to-code:explore` without a Claude Code step

### Requirement: An optional part may be bound to one harness
A skill of an optional part MAY work in one supported harness only. Such a skill SHALL name that harness in its first paragraph, and SHALL stop with one line that names the reason when a session of another harness loads it. Every other skill of the plugin SHALL work in each supported harness, as before. The chief of staff skill and the worker skill SHALL be bound to Claude Code. In a harness other than Claude Code, the value `chief` of `agents.autonomy` SHALL act as `run`.

#### Scenario: The chief of staff skill is loaded in agy
- **WHEN** a session in `agy` loads the chief of staff skill
- **THEN** the session starts no worker session and writes no file
- **AND** its answer is one line that says the chief of staff needs Claude Code

#### Scenario: The rest of the plugin in agy
- **WHEN** a session in `agy` runs a step command in a repo with `agents.autonomy: chief`
- **THEN** the step command runs at `run`, and names `chief` acting as `run` in its first answer

### Requirement: The hooks of the plugin are bound to Claude Code
The plugin SHALL ship its hooks for Claude Code only, in a hook config that the Claude Code manifest names. Each hook SHALL run the hook script by its path in the plugin folder. The tree SHALL hold no `hooks.json` at its root and none in a folder `hooks`, so that `agy` loads no hook of the plugin and `agy plugin validate --strict` reports no finding on a hook file.

#### Scenario: The manifest names the hook config
- **WHEN** a person reads `.claude-plugin/plugin.json`
- **THEN** its `hooks` field names a hook config file of the tree, and `.antigravity-plugin/plugin.json` holds no such field

#### Scenario: The hooks of the two texts are in the config
- **WHEN** a person reads the hook config
- **THEN** it holds one hook before a compaction, and one hook at the start of a session with the matcher `compact`
- **AND** each command runs the hook script under the root of the plugin

#### Scenario: The hook of the saved summary is in the config
- **WHEN** a person reads the hook config
- **THEN** it holds one hook after a compaction, and its command runs the hook script under the root of the plugin

#### Scenario: agy finds no hook file
- **WHEN** `agy plugin validate --strict` runs on the repository root
- **THEN** no finding names a hook file
- **AND** the tree holds no `hooks.json` at its root and no `hooks/hooks.json`
