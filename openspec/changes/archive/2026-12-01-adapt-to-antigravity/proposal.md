# Proposal

## Why

The flow runs in Claude Code only. Google Antigravity's CLI (`agy`) can install the plugin today, but the skill text names Claude Code mechanisms that `agy` lacks, and the repo setup and the docs name only Claude Code. A team that uses `agy`, or both tools, cannot run the flow as written.

## What Changes

- The skill text works in both tools. It does not depend on `$ARGUMENTS` substitution, and it names a mechanism (a fresh sub-agent, loading a skill, a question dialog) by its role, with the tool's own name in parentheses per harness.
- The four step commands with no `name:` in their frontmatter get one, so that `agy plugin validate --strict` passes.
- The repo ships `.antigravity-plugin/plugin.json` beside `.claude-plugin/plugin.json`. Antigravity reads its own manifest first.
- `maintainer/check_tree.py` runs `agy plugin validate --strict` on the tree when `agy` is on the PATH.
- `WORKFLOW.md` and `profiles/TEMPLATE.md` name direnv (`.envrc` with `PATH_add`) as the way a repo puts its pinned OpenSpec on the PATH for any tool. No session-start hook is part of the flow. The version check stays in the repo's check command.
- The SessionStart hook in this repo's `.claude/settings.json` is removed.
- `README.md` describes the install and the repo setup for both tools.
- Skill names do not change. Both tools show plugin skills as `/idea-to-code:<skill>`.

## Capabilities

### New Capabilities
- `harness-support`: which agent harnesses the plugin supports, and what the skill text, the manifests, the repo setup and the docs must hold so that the flow runs the same in each.

### Modified Capabilities

## Impact

- Skills: `build`, `explore`, `propose`, `verify` and `commit` (`$ARGUMENTS`); `slice-build`, `grilling`, `tdd`, `propose`, `explore` and `verify` (tool names); the four step commands (`name:`).
- Manifests: a new `.antigravity-plugin/plugin.json`. The version is kept equal to `.claude-plugin/plugin.json`.
- Checks: `maintainer/check_tree.py`.
- Docs: `README.md`, `WORKFLOW.md`, `workflow.html` (kept in step by hand), `profiles/TEMPLATE.md`.
- Repo config: `.claude/settings.json`.
- Claude Code behaviour must not change: the trial covers both tools.
